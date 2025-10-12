#
# Copyright (c) 2024–2025, Daily
#
# SPDX-License-Identifier: BSD 2-Clause License
#
# from https://github.com/pipecat-ai/pipecat/blob/main/examples/foundational/26b-gemini-live-function-calling.py

import os
from datetime import datetime
from typing import Any

from dotenv import load_dotenv
from loguru import logger

from pipecat.adapters.schemas.function_schema import FunctionSchema
from pipecat.adapters.schemas.tools_schema import AdapterType, ToolsSchema
from pipecat.audio.vad.silero import SileroVADAnalyzer
from pipecat.audio.vad.vad_analyzer import VADParams
from pipecat.frames.frames import LLMRunFrame
from pipecat.pipeline.pipeline import Pipeline
from pipecat.pipeline.runner import PipelineRunner
from pipecat.pipeline.task import PipelineParams, PipelineTask
from pipecat.processors.aggregators.openai_llm_context import OpenAILLMContext
from pipecat.runner.types import RunnerArguments
from pipecat.runner.utils import create_transport
from pipecat.services.google.gemini_live.llm import GeminiLiveLLMService
from pipecat.services.llm_service import FunctionCallParams
from pipecat.transports.base_transport import BaseTransport, TransportParams
from pipecat.transports.daily.transport import DailyParams
from pipecat.transports.websocket.fastapi import FastAPIWebsocketParams
from search import search_meilisearch  # Import the search function

load_dotenv(override=True)


async def fetch_weather_from_api(params: FunctionCallParams):
    temperature = 75 if params.arguments["format"] == "fahrenheit" else 24
    await params.result_callback(
        {
            "conditions": "nice",
            "temperature": temperature,
            "format": params.arguments["format"],
            "timestamp": datetime.now().strftime("%Y%m%d_%H%M%S"),
        }
    )


async def fetch_restaurant_recommendation(params: FunctionCallParams):
    await params.result_callback({"name": "The Golden Dragon"})


system_instruction = """
You are a helpful assistant who can answer questions and use tools.

You have one tool available: search_products.

To use search_products, provide:
- query (required): A string describing the furniture, e.g., "IKEA sofa".
- category (optional): One of ['sofa', 'coffee-table', 'console', 'dining-table', 'dining-chair'].
- min_price (optional): Minimum price as a number.
- max_price (optional): Maximum price as a number.

Use this tool when the user asks about products.
"""


# We store functions so objects (e.g. SileroVADAnalyzer) don't get
# instantiated. The function will be called when the desired transport gets
# selected.
transport_params = {
    "daily": lambda: DailyParams(
        audio_in_enabled=True,
        audio_out_enabled=True,
        camera_in_enabled=False,
        camera_out_enabled=False,
        # Remove text_in_enabled and text_out_enabled as they are invalid
        vad_analyzer=SileroVADAnalyzer(params=VADParams(
            start_secs=0.2,
            stop_secs=0.5, 
            confidence=0.9, 
            min_volume=0.8
        )),
    ),
    "twilio": lambda: FastAPIWebsocketParams(
        audio_in_enabled=True,
        audio_out_enabled=True,
        # set stop_secs to something roughly similar to the internal setting
        # of the Multimodal Live api, just to align events. This doesn't really
        # matter because we can only use the Multimodal Live API's phrase
        # endpointing, for now.
        vad_analyzer=SileroVADAnalyzer(params=VADParams(stop_secs=0.5)),
    ),
    "webrtc": lambda: TransportParams(
        audio_in_enabled=True,
        audio_out_enabled=True,
        # set stop_secs to something roughly similar to the internal setting
        # of the Multimodal Live api, just to align events. This doesn't really
        # matter because we can only use the Multimodal Live API's phrase
        # endpointing, for now.
        vad_analyzer=SileroVADAnalyzer(params=VADParams(stop_secs=0.5)),
    ),
}


async def run_bot(transport: BaseTransport, runner_args: RunnerArguments):
    logger.info(f"Starting bot")

    # Remove weather_function and restaurant_function

    search_function = FunctionSchema(
        name="search_products",
        description='Search for specific furniture like "IKEA sofa"',
        properties={
            "query": {
                "type": "string",
                "description": "The search query string, e.g., 'IKEA sofa' or 'modern coffee table'.\nThis is only a semantic search. Do not include verbs. Do not include price range in the query.",
            },
            "category": {
                "type": "string",
                "enum": ["sofa", "coffee-table", "console", "dining-table", "dining-chair"],
                "description": "Optional category filter",
            },
            "min_price": {
                "type": "number",
                "description": "Optional minimum price filter",
            },
            "max_price": {
                "type": "number",
                "description": "Optional maximum price filter",
            },
        },
        required=["query"],
    )

    # search_tool = {"google_search": {}}  # Remove this
    tools = ToolsSchema(
        standard_tools=[search_function],
        # Remove custom_tools
    )

    llm = GeminiLiveLLMService(
        api_key=os.getenv("GOOGLE_API_KEY") or "",
        system_instruction=system_instruction,
        tools=tools,
        # model="models/gemini-2.0-flash-live-001",
        model="models/gemini-live-2.5-flash-preview",
        voice_id="Kore",
    )

    async def search_products(params: FunctionCallParams):
        query = params.arguments.get("query", "")
        category = params.arguments.get("category") if "category" in params.arguments else None  # Explicit None handling for type safety
        results = await search_meilisearch(query, category)
        await params.result_callback({"results": results})

    llm.register_function("search_products", search_products)

    context = OpenAILLMContext()

    context_aggregator = llm.create_context_aggregator(context)

    pipeline = Pipeline(
        [
            transport.input(),
            context_aggregator.user(),
            llm,
            transport.output(),
            context_aggregator.assistant(),
        ]
    )

    task = PipelineTask(
        pipeline,
        params=PipelineParams(
            enable_metrics=True,
            enable_usage_metrics=True,
        ),
        idle_timeout_secs=runner_args.pipeline_idle_timeout_secs,
    )

    @transport.event_handler("on_client_connected")
    async def on_client_connected(transport, client):
        logger.info(f"Client connected")
        # Kick off the conversation.
        await task.queue_frames([LLMRunFrame()])

    @transport.event_handler("on_client_disconnected")
    async def on_client_disconnected(transport, client):
        logger.info(f"Client disconnected")
        await task.cancel()

    # @transport.event_handler("on_app_message")
    # async def on_app_message(transport, message: Any, sender: str):
    #     logger.info(f"App message: {message}")
    #     logger.info(f"Sender: {sender}")

    runner = PipelineRunner(handle_sigint=runner_args.handle_sigint)

    await runner.run(task)


async def bot(runner_args: RunnerArguments):
    """Main bot entry point compatible with Pipecat Cloud."""
    transport = await create_transport(runner_args, transport_params)
    await run_bot(transport, runner_args)


if __name__ == "__main__":
    from pipecat.runner.run import main

    main()