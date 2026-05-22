### Tool Use Pattern

LLM has the ability to invoke external functions or API to interact with the outside
world, retrieve information, or perform actions.  This pattern often referred to as
Function Calling and is the most widely recognized pattern.  The LLM is provided with definitions
(name, description, input schema) of a available tools (functions, APIs,
databases, etc.). Based on the user query, the LLM can decide to call one or more
tools by generating a structured output (like JSON) matching the required schema.
The output is used to execute the actual external tool/function, and the result is
returned to the LLM.  The LLM then used this result to formulate its final response
to the user.  This vastly extends the LLM's capabilities beyond its training data.

## Use Cases

1. Booking appointments using a calendar API.
2. Retrieving real-time stock price via a financial API.
3. Searching a vector database for relevant documents (RAG).
4. Controlling smart home devices.
5. Executing code snippets.
