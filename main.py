import os
import requests
from dotenv import load_dotenv
import json
from google import genai

load_dotenv()

OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY")

# Helper: turn a city name into coordinates
# Helper: turn a city name into coordinates
def get_coordinates(city):
    try:
        url = "http://api.openweathermap.org/geo/1.0/direct"
        settings = {"q": city, "limit": 1, "appid": OPENWEATHER_API_KEY}
        data = requests.get(url, params=settings).json()

        # Make sure we actually got a usable result
        if not data or not isinstance(data, list) or len(data) == 0:
            return None, None

        return data[0]["lat"], data[0]["lon"]
    except:
        return None, None
    
# TOOL 1: get air quality for a city
def get_air_quality(city):
    lat, lon = get_coordinates(city)
    if lat is None:
        return f"Could not find the city '{city}'."
    url = "http://api.openweathermap.org/data/2.5/air_pollution"
    settings = {"lat": lat, "lon": lon, "appid": OPENWEATHER_API_KEY}
    data = requests.get(url, params=settings).json()
    aqi = data["list"][0]["main"]["aqi"]
    levels = {1: "Good", 2: "Fair", 3: "Moderate", 4: "Poor", 5: "Very Poor"}
    return f"Air quality in {city}: {levels[aqi]} (AQI {aqi} out of 5)."

# TOOL 2: get current weather for a city
def get_weather(city):
    lat, lon = get_coordinates(city)
    if lat is None:
        return f"Could not find the city '{city}'."
    url = "http://api.openweathermap.org/data/2.5/weather"
    settings = {"lat": lat, "lon": lon, "appid": OPENWEATHER_API_KEY, "units": "metric"}
    data = requests.get(url, params=settings).json()
    temp = data["main"]["temp"]
    description = data["weather"][0]["description"]
    return f"Weather in {city}: {temp}°C, {description}."



client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# The agent's "brain": decide which tools to use for a request
def decide_tools(user_request):
    prompt = f"""
    You are an assistant that decides which tools to use to help a user.

    Available tools:
    - "air_quality": checks the air pollution level in a city
    - "weather": checks the current weather in a city

    The user said: "{user_request}"

    Decide which tools are needed and for which city. If only a city is 
    mentioned and no task (activity), just tell about both API and weather of that city.
    Respond with ONLY a JSON object in exactly this format, nothing else:
    {{"city": "the city name", "tools": ["air_quality", "weather"]}}

    Include only the tools that are actually useful for the request.
    """

    
    # Try to read the AI's decision safely
    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )
        raw = response.text.strip().replace("```json", "").replace("```", "")
        decision = json.loads(raw)
        return decision
    except Exception as e:
        print("(The AI service had a problem, possibly a rate limit. Try again in a moment.)")
        return None
# Take the AI's decision and actually run the chosen tools
def run_tools(decision):
    city = decision["city"]
    results = []

    for tool in decision["tools"]:
        if tool == "air_quality":
            results.append(get_air_quality(city))
        elif tool == "weather":
            results.append(get_weather(city))

    # Join all the tool results into one text block
    return "\n".join(results)

# Give the AI the tool results and let it write real advice
def give_advice(user_request, tool_results):
    prompt = f"""
    The user said: "{user_request}"

    Here is the current environmental data that was gathered:
    {tool_results}

    Based on this real data, give the user friendly, practical advice about
    their plan. Mention the air quality and/or weather, and whether it's a
    good idea. Keep it short and helpful. If the task (activity) is not mentioned
    and only the city is mentioned, then tell about the API and weather and what are the few activities that they 
    can do in those conditions
    """

    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )
        return response.text
    except Exception:
        return "Sorry, I couldn't generate advice right now (the AI service may be busy). Please try again in a moment."

# The full agent flow
print("Environmental Research Agent ready!")
print("Tell me your plans and I'll check the conditions. Type 'quit' to stop.")
print()

while True:
    user_request = input("What are you planning to do, and where? ")

    if user_request.lower() == "quit":
        print("Stay safe out there!")
        break

    print("\nThinking about which tools to use...")
    decision = decide_tools(user_request)

    # Check 1: did the brain give us a usable decision?
    if decision is None or "city" not in decision or "tools" not in decision:
        print("Sorry, I couldn't understand that request. Try naming an activity and a city.")
        print()
        continue

    print("Decided to use:", decision["tools"], "for", decision["city"])

    # Check: is the city real? (get_coordinates returns None for fake cities)
    city = decision["city"]
    if not city or str(city).lower() == "none":
        print("I couldn't understand that request. Try naming an activity and a real city.")
        print()
        continue

    # Check: is the city real? (get_coordinates returns None for fake cities)
    lat, lon = get_coordinates(city)
    if lat is None:
        print("I couldn't find that city. Check the spelling and try again.")
        print()
        continue

    # Check: did the AI find any useful tool for this request?
    if len(decision["tools"]) == 0:
        print("I can only check air quality and weather right now, so I can't help with that specific request. Try asking about conditions for an outdoor activity!")
        print()
        continue

    
    print("Gathering live data...")
    tool_results = run_tools(decision)

    # Check 2: did the tools actually return anything useful?
    if not tool_results.strip():
        print("I couldn't gather any data for that. Check the city name and try again.")
        print()
        continue

    print(tool_results)

    print("\nHere's my advice:")
    advice = give_advice(user_request, tool_results)
    print(advice)
    print()