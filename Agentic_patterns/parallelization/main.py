import os
from dotenv import load_dotenv
from google import genai
import asyncio
import time

load_dotenv()
api = os.getenv("GEMINI_API_KEY")

client = genai.Client(api_key=api)

async def generate_content(prompt: str) -> str:
        response = await client.aio.models.generate_content(
            model="gemini-2.0-flash",
            contents=prompt
        )
        return response.text.strip()

async def parallel_tasks():
    # Define Parallel Tasks
    topic = "a friendly robot exploring a jungle"
    prompts = [
        f"Write a short story about {topic}.",
        f"Create a poem about {topic}.",
        f"Generate a list of 5 interesting facts about {topic}.",
        f"Describe the main character in a story about {topic}.",
        f"Suggest a title for a story about {topic}."
    ]

    # Execute Tasks in Parallel/ Concurrently
    start_time = time.time()
    tasks = [generate_content(prompt) for prompt in prompts]
    results = await asyncio.gather(*tasks)
    end_time = time.time()
    print(f"Parallel tasks completed in {end_time - start_time:.2f} seconds.")

    print("\n---- Individual Results ----")
    for i, result in enumerate(results):
        print(f"Result {i+1}: {result}")


    # Aggregate results and generate final story
    story_ideas = '\n'.join([f"Idea {i+1}: {result}" for i, result in enumerate(results)])
    aggregation_prompt = f"Combine the following ideas into a cohesive short story:\n{story_ideas}"
    aggregation_response = await client.aio.models.generate_content(
        model="gemini-2.5-flash",
        contents=aggregation_prompt
    )
    return aggregation_response.text.strip()

# Run the parallel tasks
# result = await parallel_tasks()
# print(f"\n---- Final Aggregated Story ----\n{result}")
async def main():
    await asyncio.gather(parallel_tasks())

if __name__ == "__main__":

    result = asyncio.run(main())
    # result = await parallel_tasks()
    print(f"\n--- Aggregated Summary ---\n{result}")