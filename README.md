# Smart furniture search with Gemini 2.5 Live Preview and Pipecat

## Intro

Hi, I'm the CTO of elephantroom, a startup creating an app for instant 3D interior design.

Today I thought about integrating our existing semantic search, with pipecat and Gemini Live.

## Demo Video
https://youtube.com/shorts/2KPJtRNfo5k?feature=share

## Technical details

This project implements a smart furniture search backend using Pipecat-ai and Google Gemini Live.

### LLM Model
- Google Gemini Live 2.5 Flash Preview (`models/gemini-live-2.5-flash-preview`)

### Key Backend Packages
- **pipecat-ai**: Core framework for building the voice AI pipeline
- **meilisearch-python-sdk**: For semantic search integration
- **loguru**: Logging utility
- **python-dotenv**: Environment variable management

(Full dependencies can be found in `uv.lock`)

### Frontend Integration
The mobile app (from elephantroom-mobile-app) integrates with this backend using:
- **@pipecat-ai/react-native-daily-transport**: For WebRTC transport
- **@daily-co/react-native-daily-js**: Daily.co WebRTC client
- **@daily-co/react-native-webrtc**: WebRTC implementation
- Expo and React Native for the app framework

The chatbot connects to the backend endpoint via PipecatClient.
