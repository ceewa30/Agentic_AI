import os
from dotenv import load_dotenv
from google import genai
from pydantic import BaseModel, Field
from typing import List

load_dotenv()
api = os.getenv("GEMINI_API_KEY")

client = genai.Client(api_key=api)

class Task(BaseModel):
    task_id: int
    description: str
    assigned_to: str = Field(description="Which worker type should handle this? E.g., Researcher, Writer, Coder")

class Plan(BaseModel):
    goal: str
    steps: List[Task]


# Step 1: Generate the Plan (Planner LLM)
user_goal = "Write a short blog post about the benefits of AI agents."

prompt_planner = f"""
Create a step-by-step plan to achieve the following goal.
Assign each step to a hypothetical worker type (Researcher, Writer, Coder).

Goal: {user_goal}
"""

print(f"Goal: {user_goal}")
print("Generateing Plan...")

## Use a model capable of planning and structured output
response_plan = client.models.generate_content(
    model='gemini-2.0-flash',
    contents=prompt_planner,
    config={
        'response_mime_type': 'application/json',
        'response_schema': Plan,
    },
)

for step in response_plan.parsed.steps:
    print(f"Step {step.task_id}: {step.description} (Assigned to: {step.assigned_to})")
