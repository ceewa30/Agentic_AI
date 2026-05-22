### Evaluator-optimizer

Evaluator-optimizer is a pattern that has an LLM generator and an LLM evaluator. The
generator generates a soultion and the evaluator evaluates if the solution is good enough.
If it's not, the generator is given feedback and it generates a new solution. This
process is repeated until the soultion is good enough.



                              Solution
                              <-----
User Query ---> LLM Generator ----->     LLM Evaluator ----> Final Output
                              Rejected                Accepted
                               with
                               feedback

## Use Case:

1. Content generation that must match certain guidelines such as writing with a particular style.

2. Improving search results iteratively