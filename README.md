# Environmental Research Agent

An AI agent that helps you plan outdoor activities by checking live environmental conditions. Tell it what you're planning and where, and it decides which data it needs, fetches it in real time, and gives you practical advice.

## What makes this an "agent"
Unlike a chatbot that just answers questions, this program takes actions. The AI decides which tools to use for each request, the code runs those tools to gather live data, and the AI then reasons over the real results to give grounded advice. This is the decide -> act -> observe -> respond loop that underpins modern AI agents.

## What it does
- Takes a natural-language request (e.g. "I'm going for a run in Perth")
- Uses an AI model to decide which tools are needed and for which city
- Runs the chosen tools to fetch live data:
  - Air quality tool (real-time pollution index)
  - Weather tool (current temperature and conditions)
- Feeds the real data back to the AI to generate friendly, practical advice
- Runs in a loop so you can ask as many things as you like

## Robustness
The agent is built to survive real-world failures rather than crash:
- Handles unrecognized input and gibberish
- Detects missing or fake city names and responds honestly
- Distinguishes "I have no tool for that" from "I couldn't find that city"
- Catches API failures and rate limits gracefully instead of crashing
- Guards every external call (weather service, air service, AI model) against unexpected responses

## What I learned
- Building an AI agent with the decide -> act -> observe -> respond loop
- Giving an AI a set of tools and letting it choose which to use
- Using structured JSON so the AI's decisions can be read and acted on by code
- Combining multiple live data sources into a single useful answer
- Layered error handling for bad input, fake cities, out-of-scope requests, and API/rate-limit failures
- Managing multiple API keys safely with a .env file

## How to run it
1. Get a free Gemini API key from Google AI Studio and a free OpenWeatherMap API key
2. Create a .env file in the project folder containing two lines: GEMINI_API_KEY=your_gemini_key and OPENWEATHER_API_KEY=your_openweather_key
3. Install dependencies: py -m pip install google-genai python-dotenv requests
4. Run the program: python main.py
5. Type a plan like "going for a walk in Perth" and get live advice

## Tech used
- Python
- Google Gemini API (tool-use decisions and advice generation)
- OpenWeatherMap API (live air quality and weather data)
- Agent architecture with structured JSON tool selection