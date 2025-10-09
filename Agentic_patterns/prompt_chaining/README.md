## Prompt Chaining - Workflow

The output of one LLM call sequentially feeds into the input of the next LLM call.
This pattern decomposes a task into a fixed sequence of steps.  Each steps is handled by
an LLM call that processes the output from the preceding one.  It's suitable for tasks
that can be cleanly broken down into predictable, sequential subtasks.

## Use Cases:

1. Generating a structured document: LLM 1 create an outline, LLM 2 validates the outline
against criteria, LLM 3 writes the content based on the validated outline.

2. Multi-step data processing: Extracting information, transforming it, and then summarizing it.

3. Generating newsletters based on curated inputs.

user query ------> LLM 1 -----> output 1 -----> LLM 2 ------> Final Output


## Requirement to Install

pip install google-genai

pip install python-dotenv