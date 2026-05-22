import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

import requests

# replace the "demo" apikey below with your own key from https://www.alphavantage.co/support/#api-key
url = 'https://www.alphavantage.co/query?function=TIME_SERIES_INTRADAY&symbol=IBM&interval=5min&apikey=SF19ORLCZO1U8JPG'
r = requests.get(url)
data = r.json()

print(data['Meta Data'])
print(data['Time Series (5min)'])

# Configure the client (ensure GEMINI_API_KEY is set in your environment)
load_dotenv()
api = os.getenv("GEMINI_API_KEY")

client = genai.Client(api_key=api)

# WEATHER_API_KEY = os.getenv("WEATHER_API_KEY")
# if not WEATHER_API_KEY:
#     raise ValueError("Please set the WEATHER_API_KEY environment variable.")
# WEATHER_API_URL = "http://api.weatherapi.com/v1/current.json"
# import requests
# import json

# def get_weather(city):
#     params = {
#         "key": WEATHER_API_KEY,
#         "q": city
#     }
#     response = requests.get(WEATHER_API_URL, params=params)
#     if response.status_code == 200:
#         data = response.json()
#         return f"The current temperature in {city} is {data['current']['temp_c']}°C with {data['current']['condition']['text']}."
#     else:
#         return "Sorry, I couldn't fetch the weather information right now."

# Define the function declaration for the model
weather_function = {
    "name": "get_current_temperature",
    "description": "Gets the current temperature for a given location.",
    "parameters": {
        "type": "object",
        "properties": {
            "location": {
                "type": "string",
                "description": "The city name, e.g. San Francisco",
            },
        },
        "required": ["location"],
    },
}

def get_current_temperature(location: str) -> dict:
    # Simulated response for demonstration purposes
    # return {"temperature": "15", "unit": "Celsius"}
    return {"temperature": "20", "unit": "Celsius"}


# Create the config object as shown in the user's example
# Use client.models.generate_content with model, contents and config
tools = types.Tool(function_declarations=[weather_function])
contents = ["What's the temperature in London right now?"]
response = client.models.generate_content(
    model="gemini-2.0-flash",
    contents=contents,
    config = types.GenerateContentConfig(tools=[tools])
)

# Process the Response (Check for Function Call)
response_part = response.candidates[0].content.parts[0]
if response_part.function_call:
    function_call = response_part.function_call
    print(f"Function to call: {function_call.name}")
    print(f"Arguments: {dict(function_call.args)}")

    # Execute the Function
    if function_call.name == "get_current_temperature":
        # Call the actual function
        api_result = get_current_temperature(*function_call.args)
        # Append function call and result of the function execution to contents
        follow_up_contents = [
            types.Part(function_call=function_call),
            types.Part.from_function_response(
                name="get_current_temperature",
                response=api_result
            )
        ]

        # Generate final response
        response_final = client.models.generate_content(
            model="gemini-2.0-flash",
            contents=contents + follow_up_contents,
            config=types.GenerateContentConfig(tools=[tools])
        )
        print(response_final.text)

    else:
        print(f"Error: Unknown function call requested: {function_call.name}")
else:
    print("No function call detected in the response.")
    print(response.text)
