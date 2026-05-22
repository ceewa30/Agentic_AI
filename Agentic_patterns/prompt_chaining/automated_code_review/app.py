import os
from openai import OpenAI
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv(override=True)

openai_api_key = os.getenv('OPENAI_API_KEY')
if openai_api_key:
    print(f"OpenAI API Key exists and begins {openai_api_key[:8]}")
else:
    print("OpenAI API Key not set - please head to the troubleshooting guide in the setup folder")

# Initialize OpenAI client
openai = OpenAI()

# Using gpt-4o-mini for rapid, cost-effective structural code review and refactoring suggestions
MODEL_NAME = "gpt-4o-mini"

def generate_code_review_and_refactor_pipeline(code_snippet: str) -> str:
    """
    Generates a code review and refactored code snippet using OpenAI's GPT-4o-mini model.

    Args:
        code_snippet (str): The original code snippet to be reviewed and refactored.

    Returns:
        str: The generated code review and refactored code snippet.
    """
    # NODE 1: Code Review Analysis
    print("Initiating automated code review and refactoring process...")
    prompt_node_1 = f"""
    You are an expert software engineer performing an automated code review.
    Analyze the following raw Python code snippet for potential issues, including but not limited to:
    - Code readability and maintainability
    - Performance optimizations
    - Security vulnerabilities
    - Adherence to best practices and coding standards
    e.g., SQL injection risks, inefficient algorithms, lack of error handling, resouce leaks, bad memory handling, nested loops, etc.

    Code Snippet:
    ```python
    {code_snippet}
    ```

    List the flaws clearly as a bulleted list. Do not write any code yet.
    """
    print(" Running Node 1: Code Review Analysis...")
    node_1_response = openai.chat.completions.create(
        model=MODEL_NAME,
        messages=[{"role": "user", "content": prompt_node_1}],
        temperature=0.2
    )

    audit_results = node_1_response.choices[0].message.content.strip()
    print("\nNode 1 - Code Review Analysis Results:\n")

    # NODE 2: Refactoring Suggestions
    prompt_node_2 = f"""
    You are an exper software engineer tasked with refactoring code based on a code review analysis.
    Take the original raw Python code snippet and the following code review analysis results to generate
    a refactored version of the code snippet that addresses the identified issues.

    Original Code Snippet:
    ```python
    {code_snippet}
    ```
    Here are the identified issues from the code review:
    {audit_results}
    Refactor the original code snippet to address the identified issues.
    Ensure that the refactored code is more secure, efficient, and adheres to best practices.
    Provide only the refactored code snippet without any explanations and commented python code inside standard markdown.
    """
    print(" Running Node 2: Refactoring Suggestions...")
    node_2_response = openai.chat.completions.create(
        model=MODEL_NAME,
        messages=[{"role": "user", "content": prompt_node_2}],
        temperature=0.4
    )
    refactored_code = node_2_response.choices[0].message.content.strip()
    print("Node 2 - Refactored Code Snippet:")


    # NODE 3: The QA ENGINEER (Test Suite Generation)
    prompt_node_3 = f"""
    You are a meticulous QA engineer responsible for generating a comprehensive test suite based on the original and refactored code snippets.
    Given the original code snippet, the code review analysis results, and the refactored code snippet,
    create a set of unit tests that validate the functionality and correctness of the refactored code.
    Ensure that the test suite covers all critical paths, edge cases, and potential failure points identified in the code review.
    Refactored Code Snippet:
    ```python
    {refactored_code}
    ```
    Return only the test suite code without any explanations and commented python code inside standard markdown.
    """
    print(" Running Node 3: Test Suite Generation...")
    node_3_response = openai.chat.completions.create(
        model=MODEL_NAME,
        messages=[{"role": "user", "content": prompt_node_3}],
        temperature=0.3
    )
    test_suite_code = node_3_response.choices[0].message.content.strip()
    print("Node 3 - Generated Test Suite:")

    return {
        "code_review_analysis": audit_results,
        "refactored_code": refactored_code,
        "test_suite": test_suite_code
    }


# --- Exceute the code review and refactoring pipeline with a sample code snippet ---
if __name__ == "__main__":
    # Vulnerable to SQL injection, inefficient algorithm, and lack of error handling
    problematic_code_snippet = """
    import sqlite3
    def get_user_data(user_id):
        conn = sqlite3.connect('users.db')
        cursor = conn.cursor()
        query = f"SELECT * FROM users WHERE id = {user_id}"
        cursor.execute(query)
        result = cursor.fetchone()

        # Performance/Resource Flaw: Opening a file without with-statement
        log_file = open('access.log', 'a')
        log_file.write(f"Accessed user data for user_id: {user_id}\\n")
        log_file.close()
        return result
    """
    try:
            results = generate_code_review_and_refactor_pipeline(problematic_code_snippet)
            print("\nFinal Results:")
            print("Code Review Analysis:\n", results["code_review_analysis"])
            print("\nRefactored Code Snippet:\n", results["refactored_code"])
            print("\nGenerated Test Suite:\n", results["test_suite"])
    except Exception as e:
        print("An error occurred during the code review and refactoring process:", str(e))
