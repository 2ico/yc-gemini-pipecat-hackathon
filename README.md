# Smart furniture search with Gemini 2.5 Live Preview and Pipecat

## 1. What is this?

Hi, I'm the CTO of elephantroom.ai, a startup deveolping an iOS app for instant 3D interior design.

Today I thought about integrating our existing semantic search with pipecat and Gemini Live.

## 2. Demo video

https://youtube.com/shorts/2KPJtRNfo5k?feature=share

## 3. Describe how you used Gemini models and Pipecat

I used the Gemini Live 2.5 Flash Preview model (`models/gemini-live-2.5-flash-preview`) integrated via Pipecat's GeminiLiveLLMService. Pipecat handles the voice AI pipeline transport (Daily.co WebRTC), and function calling. The LLM processes user voice queries for furniture search, calls a search function, and responds conversationally while displaying results in the mobile app.

On the mobile frontend in Expo, I integrated PipecatClient with the following packages:
- "@pipecat-ai/react-native-daily-transport": "^1.2.0"
- "@daily-co/react-native-daily-js": "^0.79.0"
- "@daily-co/react-native-webrtc": "^124.0.6-daily.1"

Running on:
- "expo": "~53.0.20"
- "react-native": "0.79.6"

## 4. Describe other tools you used

- **Meilisearch**: For semantic search of furniture products, integrated via meilisearch-python-sdk.
- **Daily.co**: For WebRTC transport in Pipecat (via @daily-co/react-native-daily-js and related packages in the mobile app).
- **Expo and React Native**: For the mobile frontend, with PipecatClient for connecting to the backend.
- **Loguru**: For logging in the backend.

## 5. Tell us what you did new during the hackathon.

This builds on our existing elephantroom app and semantic search backend. New during the hackathon:
- Integrated Pipecat Daily transport on React Native Expo@53.
- Set up a server with /start endpoint and Daily transport
- Set up Gemini Live API with function calling for search and product display (couldn't ship product_display in the frontend).
- Connected search to an existing Meilisearch index
- Tried calling sendText from the client to update the state about the client state. (couldn't make it to work)
- Created custom message processor in Pipecat to send product data to the client (couldn't make it work).
- Updated the mobile app's chatbot screen to handle real-time voice interaction and display search results dynamically.

Pre-existing: Core expo structure, 3D furniture visualization, Meilisearch index.

## 6. Give feedback on the tools you used. Sharing is caring. We want your feedback. There will be a special judges' prize for best feedback. Google is particularly interested in feedback on the Live API. So if you used the Live API in your project, please take a little bit of time to write up notes on your experience.

### Gemini Live API:
Excellent latency and intelligence.

Only complaint: sometimes it'll pick up the wrong language at the beginning and be stuck on that language.

### Pipecat on React Native / Expo:
Building on React Native was very challenging. I was constrained to use expo@53 from my existing app as I was hoping to integrate the 3D view with voice commands eventually.

However, it turned out impossible to even send a text message in the RTVI channel, thus all the information from client to server had to be sent via voice only. 

Overall, the combination enabled a polished voice search experience quickly.
