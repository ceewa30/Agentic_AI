## Parallelization

A task is broken down into independent subtasks that are processed simultaneously
by multiple LLMs, with their outputs being aggregated.  This pattern uses
concurrency for tasks.  The initial query (or parts of it) is sent to multiple LLMs in
parallel with individual prompts/goals. Once all branches are complete, their
individual results are collected and passed to a final aggregator LLM, which
synthesizes them into the final response. This can improve latency if subtasks don't
depend on each other, or enhance quality through techniques like majority voting or generating diverse options.

## Use Cases:
1. RAG with query decomposition: Breaking a complex query into sub-queries,
running retrievals for each in parallel, and synthesizing the results.

2. Analyzing large documents: Dividing the document into sections, summarizing
each section in parallel, and then combining the summaries.

3. Generating multiple perspectives: Asking multiple LLMs the same question with
different persona prompts and aggregating their responses.

4. Map-reduce style operations on data.


                                 |------> LLM 1 ---->|
                                 |                   |
User Query ----> Coordinator---->|------> LLM 1 ---->|-----> Aggregator ----> Final Output
                                 |                   |
                                 |------> LLM 2 ---->|

Coordinator - python code
Aggregator - Python code used to stiches the output