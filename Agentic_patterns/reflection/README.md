## Reflection pattern / Evaluator-Optimizer

An agent evaluates its own output and uses that feedback to refine its response
iteratively.  This pattern is also known as Evaluator-Optimizer and uses a self correction loop.

An inital LLM generates a response or completes a task.

A second LLM step (or even the same LLM with a different prompt) then acts as a reflector or
evaluator, critiquing the intial output against the requirements or desire quality.
The critique (feedback) is then fed backm prompting the LLM to produce a refined output.
This cycle can repeat until the evaluator confirms the requirements are met or a satisfing output is achieved.

## Use Cases:
1. Code generation: Writing code, executing it, using error messages or test results as feedback to fix bugs.
2. Writing and refinement: Generating a draft, reflecting on its clarity and tone, and then revising it.
3. Complex problem solving:  Generating a plan, evaluating its feasibility, and refining it based on the evaluation.
4. Informtion retrieval: Searching for information and using an evaluator LLM to check if all required details were found before
presenting the answer.


                                |---> Output -----> |
                                |                   |
User Query ---> LLM Generate -->|                   |---> LLM Reflect ---> Accepted ----> Final Output
                                |                   |
                                |----> Critique --->|