import os
from dotenv import load_dotenv
from google import genai
from pydantic import BaseModel, ConfigDict
import enum

# Configure the client (ensure GEMINI_API_KEY is set in your environment)
load_dotenv()
api = os.getenv("GEMINI_API_KEY")

client = genai.Client(api_key=api)


# Define Routing Schema
class Category(enum.Enum):
    WEATHER = "weather"
    SCIENCE = "science"
    SPORTS = "sports"
    POLITICS = "politics"
    ENTERTAINMENT = "entertainment"
    UNKNOWN = "unknown"

class RoutingDecision(BaseModel):
    category: Category
    reasoning: str

# Step 1: Route the Query
# user_query = "What's the weather like in Paris?"
# user_query = "Explain quantum physics simply."
# user_query = "What is the capital of France?"
# user_query = "Which of the teams won the ICC world cup?"
# user_query = "Tell me about the latest advancements in quantum computing."
user_query = "What's the latest movie released by Marvel?"
# user_query = "Who is the current president of the United States?"


prompt_router = f"""
Analyze the user query below and determine its category.
Categories:
- weather: For questions about weather conditions.
- science: For questions about science.
- sports: For questions about sports events, teams, or athletes.
- politics: For questions about political events, figures, or policies.
- entertainment: For questions about movies, music, or celebrities.
- unknown: If the category is unclear.

Query: {user_query}
"""

# Use client.models.generate_content with config for structured output
response_router = client.models.generate_content(
    model= 'gemini-2.0-flash-lite',
    contents=prompt_router,
    config={
        'response_mime_type': 'application/json',
        'response_schema': RoutingDecision,
    },
)
print(f"Routing Decision: Category={response_router.parsed.category}, Reasoning={response_router.parsed.reasoning}")

# Step 2: Handoff based on Routing
final_response = ""
if response_router.parsed.category == Category.WEATHER:
    weather_prompt = f"Provide a brief weather forecast for the location mentioned in: '{user_query}'"
    weather_response = client.models.generate_content(
        model='gemini-2.0-flash',
        contents=weather_prompt
    )
    final_response = weather_response.text.strip()
elif response_router.parsed.category == Category.SCIENCE:
    science_response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=user_query
    )
    final_response = science_response.text.strip()
elif response_router.parsed.category == Category.SPORTS:
    sports_response = client.models.generate_content(
        model="gemini-2.0-flash",
        contents=user_query
    )
    final_response = sports_response.text.strip()
elif response_router.parsed.category == Category.POLITICS:
    politics_response = client.models.generate_content(
        model="gemini-2.0-flash",
        contents=user_query
    )
    final_response = politics_response.text.strip()
elif response_router.parsed.category == Category.ENTERTAINMENT:
    entertainment_response = client.models.generate_content(
        model="gemini-2.0-flash",
        contents=user_query
    )
    final_response = entertainment_response.text.strip()
else:
    unknown_response = client.models.generate_content(
        model="gemini-2.0-flash-lite",
        contents=f"The user query is: {prompt_router}, but could not be answered. Here is the reasoning: {response_router.parsed.reasoning}. Write a helpful response to the user for him to try again."
    )
    final_response = unknown_response.text.strip()
print(f"\nFinal Response: {final_response}")
