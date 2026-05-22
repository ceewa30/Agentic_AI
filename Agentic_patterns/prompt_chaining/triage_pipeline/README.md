# 🏦 Fintech Loan Risk & KYC Triage Pipeline

An enterprise-grade, asynchronous 4-Stage Sequential Prompt Chaining Pipeline built with FastAPI and OpenAI (gpt-4o-mini). This system ingests unorganized financial data and raw bank statements, runs deterministic financial arithmetic, audits regulatory compliance boundaries, and generates structured executive credit memorandums in seconds.

# 🚀 Key Features
    Structured Data Ingestion: Strongly typed schemas via Pydantic.
    Deterministic Guardrails: Financial arithmetic (DTI calculations) executed natively via Python Decimal to completely eliminate LLM math hallucinations.
    Sequential Chaining: Breaks down underwriting tasks into 4 isolated, highly specialized LLM nodes.
    JSON-Enforced Outputs: Enforces strict response_format constraints for predictable downstream data mapping.
    Enterprise Architecture: Configured with production JSON logging, resilience retry structures, and multi-worker execution ready for cloud hosting.

# 🏗️ Pipeline Architecture
t
    [Incoming Application Payload]
               │
               ▼
   [Node 1: Transaction Categorizer] ──> Extracts Structured Streams (JSON)
               │
               ▼
   [Deterministic Math Bridge] ────────> Calculates Real Debt-to-Income (DTI) via Python
               │
               ▼
   [Node 2: Use-of-Proceeds Analyst] ──> Drafts Contextual Risk Narratives
               │
               ▼
   [Node 3: Regulatory Gatekeeper] ────> Validates Compliance & KYC Red Flags
               │
               ▼
   [Node 4: Automated Underwriter] ────> Synthesizes All Assets into a Credit Memo
               │
               ▼
    [PipeLineRequest Data Asset]

## 🛠️ Tech Stack & Dependencies

Framework: FastAPI (Asynchronous Python Web API Engine)
Core Validator: Pydantic v2 (Data parsing and validation contracts)
AI Engine: OpenAI SDK (gpt-4o-mini)
Server Gateway: Uvicorn / Gunicorn (Asynchronous Server Gateway Interfaces)
Resilience: Tenacity (Exponential backoff retry utilities)

## ⚙️ Quick Start

1. Prerequisites
    Ensure you have Python 3.12+ installed on your system.

2. Environment Configuration
    Create a .env file in the root project directory:

    envOPENAI_API_KEY="sk-proj-..."

3. Installation
    Activate your virtual environment and install dependencies:

    # Activate your environment

    source .venv/bin/activate

    # On Windows use:

    .venv\Scripts\activate

# Install required modules
    pip install fastapi uvicorn pydantic openai python-dotenv tenacity python-json-logger requests

4. Run the Application Local ServerExecute the server using Uvicorn.
    By default, it will listen on port 8000:

    uvicorn main:app --host 127.0.0.1 --port 8000 --reload

## 📡 API Specification
    Triage Loan Application

        Endpoint: /api/v1/triage-load
        Method: POST
        Headers: Content-Type: application/json

    # Request Payload Example

    json{
        "application_id": "CUST-1001",
        "monthly_debt_payments": 1200.00,
        "loan_justification": "We need $25,000 to purchase manufacturing equipment and expand warehouse storage to fulfill a new vendor contract.",
        "raw_bank_transactions": "04/01 ACH Deposit Stripe Vendor Payout +$8500.00. 04/02 Wire Transfer Outbound Landlord Rent -$2100.00. 04/05 Online Transfer BillPay AWS Cloud -$450.00. 04/15 ACH Deposit Stripe Vendor Payout +$4000.00. 04/18 ATM Withdrawal Overdraft Fee -$35.00."
        }

# Test via Curl Command

Open a separate terminal window and run this single-line command:

curl -X 'POST' 'http://127.0.0' -H 'Content-Type: application/json' -H 'accept: application/json' -d '{"application_id": "CUST-1001", "monthly_debt_payments": 1200.00, "loan_justification": "We need $25,000 to purchase manufacturing equipment and expand warehouse storage to fulfill a new vendor contract.", "raw_bank_transactions": "04/01 ACH Deposit Stripe Vendor Payout +$8500.00. 04/02 Wire Transfer Outbound Landlord Rent -$2100.00. 04/05 Online Transfer BillPay AWS Cloud -$450.00. 04/15 ACH Deposit Stripe Vendor Payout +$4000.00. 04/18 ATM Withdrawal Overdraft Fee -$35.00."}'


# 🐳 Production Deployment BlueprintContainerization (Docker)Build the standardized multi-worker production tracking container image:bashdocker build -t fintech-triage-pipeline:latest .
Use code with caution.Run the container instance safely locally:bashdocker run -d -p 8000:8000 --env-file .env fintech-triage-pipeline:latest
Use code with caution.Production ChecklistInject environment keys via a secure Vault system (e.g., AWS Secrets Manager).Run backend using Gunicorn Multi-Worker cluster strategies for high traffic concurrency.Strip or mask incoming applicant PII (Names/SSNs) prior to processing payloads at OpenAI.Ensure enterprise data policy controls are set up so underlying transaction values are never used for model training.