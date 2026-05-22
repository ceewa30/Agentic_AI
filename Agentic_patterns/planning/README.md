## Planning Pattern / Orchestrator-Workers
A central planner LLM breaks down a compled task into a dynaic list of subtasks,
which are then delegated to specialied worker agents (often using Tool Use) for
exection.  This pattern tries to solve complex problems requiring multi-step
reasoning bu creating an intial plan.  This plan is dunamically generated based
on the user input.  Subtasks are then assigned to "Worker" agents that excute them,
potentially in parallel if dependencies allow.  An "Orchestrator" or "Synthesizer" LLM
collects the results from the workers, reflects on whether the overall goal has been
achieved, and either synthesizes the final output or potentially initiates a re-planning
step if necessary.  This reduces the cognitive load on any single LLM call, improves
reasoning quality, minimizes errors, and allows for dynamic adaptation of the
workflow.  The key difference from Routing is that the Planner generates a multi-step
plan rather than selecting a single next step.


## Use Cases:
1. Complex software development tasks:  Breaking down "build a feature" into
planning, coding, testing, and documentation subtasks.

2. Research and report geeration: Planning steps like literature search, data
extration, analysis, and report writing.

3. Multi-modal tasks: Planning steps involving image generation, text analysis and
data integration.

4. Executing complex user request like "Plan a 3-day trip to Paris, book flights
and a hotel with my budgent."



                                 |------> LLM 1 ---->|
                                 |                   |
User Query ---> Orchestrator --->|------> LLM 1 ---->|-----> Synthesizer ----> Final Output
                                 |                   |
                                 |------> LLM 2 ---->|