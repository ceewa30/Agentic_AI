import os
import json
import hmac
import hashlib
import requests
from fastapi import FastAPI, Request, HTTPException, Header, BackgroundTasks
from openai import OpenAI
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv(override=True)

openai_api_key = os.getenv('OPENAI_API_KEY')
if openai_api_key:
    print(f"OpenAI API Key exists and begins {openai_api_key[:8]}")
else:
    print("OpenAI API Key not set - please head to the troubleshooting guide in the setup folder")

app = FastAPI(title="GitHub Agentic PR code review and refactoring bot")

# Initialize OpenAI client
openai = OpenAI()

# Global Configurations
MODEL_NAME = "gpt-4o-mini"
LOG_FILE_PATH = "code_review_log.txt"
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
GITHUB_WEBHOOK_SECRET = os.getenv("GITHUB_WEBHOOK_SECRET")

def generate_code_review_and_refactor_pipeline(code_snippet: str) -> dict:
    """
    Generates a code review and refactored code snippet using OpenAI's along with model.
    """
    print("Initiating automated code review and refactoring process...")

    # NODE 1: Code Review Analysis
    prompt_node_1 = f"""
    You are an expert software engineer performing an automated code review.
    Analyze the following raw Python code snippet for potential issues, including but not limited to:
    - Code readability and maintainability
    - Performance optimizations
    - Security vulnerabilities
    - Adherence to best practices and coding standards
    e.g., SQL injection risks, inefficient algorithms, lack of error handling, resource leaks, bad memory handling, nested loops, etc.

    Code Snippet:
    ```python
    {code_snippet}
    ```
    List the flaws clearly as a bulleted list. Do not write any code yet.
    """

    print("  Running Node 1: Code Review Analysis...")
    node_1_response = openai.chat.completions.create(
        model=MODEL_NAME,
        messages=[{"role": "user", "content": prompt_node_1}],
        temperature=0.2
    )
    audit_results = node_1_response.choices[0].message.content.strip()

    # NODE 2: Refactoring Suggestions
    prompt_node_2 = f"""
    You are an expert software engineer tasked with refactoring code based on a code review analysis.
    Here is the original code snippet that needs refactoring:
    ```python
    {code_snippet}
    ```
    Here are the identified issues from the code review:
    {audit_results}

    Refactor the original code snippet to address the identified issues.
    Provide only the refactored code snippet without any explanations.
    """

    print("  Running Node 2: Code Refactoring Suggestions...")
    node_2_response = openai.chat.completions.create(
        model=MODEL_NAME,
        messages=[{"role": "user", "content": prompt_node_2}],
        temperature=0.2
    )
    refactored_code = node_2_response.choices[0].message.content.strip()

    # NODE 3: Test Suite Generation
    prompt_node_3 = f"""
    You are an expert software engineer tasked with generating a test suite for a given Python code snippet.
    Here is the refactored code snippet:
    ```python
    {refactored_code}
    ```
    Generate a comprehensive test suite using the pytest framework that covers the functionality of the refactored code snippet.
    Ensure that the test suite includes tests for edge cases and potential failure scenarios.
    Provide only the test suite code without any explanations.
    """

    print("  Running Node 3: Test Suite Generation...")
    node_3_response = openai.chat.completions.create(
        model=MODEL_NAME,
        messages=[{"role": "user", "content": prompt_node_3}],
        temperature=0.2
    )
    test_suite = node_3_response.choices[0].message.content.strip()

    return {
        "code_review_analysis": audit_results,
        "refactored_code": refactored_code,
        "test_suite": test_suite
    }

# -- Webhook Security Guardrail --
def verify_github_signature(request_body: bytes, signature_header: str) -> bool:
    """
    Verifies the GitHub webhook signature to ensure that the request is authentic
    and has not been tampered with. This is a critical security measure to prevent
    unauthorized access and potential abuse of the webhook endpoint.
    """
    if not GITHUB_WEBHOOK_SECRET:
        print("GitHub webhook secret not set - skipping signature verification")
        return True
    if not signature_header:
        raise HTTPException(status_code=401, detail="Missing X-Hub-Signature-256 header")

    expected_signature = 'sha256=' + hmac.new(
        GITHUB_WEBHOOK_SECRET.encode(),
        request_body,
        hashlib.sha256
    ).hexdigest()

    if not hmac.compare_digest(signature_header, expected_signature):
        print("❌ Security Block: Cryptographic signature mismatch. Check your GitHub Secret settings.")
        raise HTTPException(status_code=401, detail="Invalid signature verification hash")

    print("🔒 Security Passed: Webhook payload signature verified successfully.")
    return True

# Background task to process the code review and refactoring pipeline
def process_code_review_pipeline(payload: dict):
    """
    Download pull request file changes, run the pipeline, and post the comment back to GitHub.
    """
    try:
        pr_data = payload.get("pull_request", {})
        comments_url = pr_data.get("comments_url")
        diff_url = pr_data.get("diff_url")

        # 1. Fetch raw diff text from GitHub
        header = {"Authorization": f"token {GITHUB_TOKEN}", "Accept": "application/vnd.github.v3.diff"}
        diff_response = requests.get(diff_url, headers=header)
        raw_diff_code = diff_response.text

        if not raw_diff_code:
            print("No code changes found in the pull request.")
            return

        # 2. Execute Prompt Chain
        pipeline_output = generate_code_review_and_refactor_pipeline(raw_diff_code)

        # 3. Format Markdown Response
        github_comment_markdown = f"""
        ### 🤖 Automated Code Review and Refactoring Results

        **Code Review Analysis:**
        {pipeline_output['code_review_analysis']}

        **Refactored Code Snippet:**
        {pipeline_output['refactored_code']}

        **Generated Test Suite:**
        {pipeline_output['test_suite']}
        """

        # 4. Post comment to GitHub
        post_headers = {"Authorization": f"Bearer {GITHUB_TOKEN}", "Accept": "application/vnd.github.v3.diff"}
        diff_response = requests.get(diff_url, headers=post_headers)
        raw_diff_code = diff_response.text

        if not raw_diff_code:
            print("No code changes found in the pull request.")
            return

        added_lines = []
        for line in raw_diff_code.splitlines():
            if line.startswith('+') and not line.startswith('+++'):
                added_lines.append(line[1:])  # Remove the '+' sign

        clean_code_snippet = "\n".join(added_lines)

        if not clean_code_snippet.strip():
            print("No added lines of code found in the pull request.")
            return

        pipeline_output = generate_code_review_and_refactor_pipeline(clean_code_snippet)

    except Exception as e:
        print("An error occurred during the code review and refactoring process:", str(e))

# ---- FastAPI Webhook Endpoint ----
@app.post("/webhooks/github")
async def github_webhook(
    request: Request,
    background_tasks: BackgroundTasks,
    x_github_event: str = Header(None),
    x_hub_signature_256: str = Header(None)
):
    body_bytes = await request.body()
    # FALLBACK ENGINE: If FastAPI fails to bind the header to the variable, extract it manually
    if not x_hub_signature_256:
        x_hub_signature_256 = request.headers.get("x-hub-signature-256")

    verify_github_signature(body_bytes, x_hub_signature_256)

    if x_github_event == 'ping':
        return {"status": "Successfully configured webhook handshake"}

    # FIXED: Restructured condition to parse pull_request event triggers correctly
    if x_github_event == 'pull_request':
        payload = json.loads(body_bytes.decode())
        action = payload.get("action")

        if action in ["opened", "synchronize"]:
            background_tasks.add_task(process_code_review_pipeline, payload)
            return {"Status": "Pull request event received. Code review process initiated."}

    return {"Status": "Event type not supported or action not relevant for code review."}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
