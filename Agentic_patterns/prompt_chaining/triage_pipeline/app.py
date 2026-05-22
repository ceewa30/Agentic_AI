import json
import os
from decimal import Decimal
from typing import Any, Dict, List
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from openai import OpenAI
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv(override=True)

openai_api_key = os.getenv('OPENAI_API_KEY')
if openai_api_key:
    print(f"OpenAI API Key exists and begins {openai_api_key[:8]}")
else:
    print("OpenAI API Key not set - please head to the troubleshooting guide in the setup folder")

app = FastAPI(title="Fintech Loan Risk & KYC Triage Pipeline")

# Initialize OpenAI client
openai = OpenAI()

# Define Pydantic models for request and response
class LoanApplicationRequest(BaseModel):
    application_id: str = Field(..., description="Unique identifier for the loan application",
                                example="CUST-1001"
                                )
    monthly_debt_payments: float = Field(..., description="Total monthly debt payments in USD",
                                        example=1500.00
                                        )
    loan_justification: str = Field(..., description="Customer's justification for the loan",
                                    example="We need $25,000 to purchase manufacturing equipment and \
                                        expand warehouse storage to fulfill a new vendor contract."
                                    )
    raw_bank_transactions: str = Field(..., description="Raw bank transaction data in JSON format",
                                        example="04/01 ACH Deposit Stripe Vendor Payout +$8500.00. 04/02 Wire Transfer \
                                            Outbound Landlord Rent -$2100.00. 04/05 Online Transfer BillPay AWS Cloud -$450.00. 04/15 \
                                                ACH Deposit Stripe Vendor Payout +$4000.00. 04/18 ATM Withdrawal Overdraft Fee -$35.00."
                                        )

class PipeLineRequest(BaseModel):
    application_id: str
    calculated_dti: float
    node_1_extracted_data: Dict[str, Any]
    node_2_risk_narrative: str
    node_3_compliance_status: str
    node_4_credit_memo: str

# Pipeline Endpoints
@app.post("/api/v1/triage-load", response_model=PipeLineRequest)
async def triage_loan_application(request: LoanApplicationRequest):
    """
    Executes a 4-stage Sequential Prompt Chaining pipeline for loan application triage,
    including Debt-to-Income Ratio (DTI) calculation, Data extraction, Risk assessment, Compliance check, and Credit memo generation.
    """
    try:
        # NODE 1: Transaction Categorization & Anomalies (The Data Cleaner)
        node_1_prompt = f"""
        Analyze the following raw bank transaction for application ID {request.application_id} and categorize each transaction into one of the following categories:
        - Total Monthly inflows
        - Total Monthly outflows
        - Anomalous Transactions (e.g., large one-time payments, irregular income, tax liens, overdrafts, gambling)

        Return your answer STRICTLY in the following JSON format:
        {{
          "total_monthly_inflows": float,
          "total_monthly_outflows": float,
          "anomalous_transactions": [
            {{
              "date": "YYYY-MM-DD",
              "description": "Transaction description",
              "amount": float,
              "anomaly_type": "e.g., large one-time payment, irregular income, tax lien, overdraft, gambling"
            }}
          ]
        }}

        Here is the raw bank transaction data:
        {request.raw_bank_transactions}
        """

        node_1_response = openai.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": node_1_prompt}],
            response_format={"type": "json_object"}
        )

        node_1_raw_string = node_1_response.choices[0].message.content

        # FIX 1: Parse string into a valid Python dictionary object
        node_1_dict = json.loads(node_1_raw_string)

        # FINTECH GUARDRAIL: Safely fetch from the parsed dictionary
        monthly_inflow = Decimal(str(node_1_dict.get("total_monthly_inflows", 0.0)))
        monthly_debt = Decimal(str(request.monthly_debt_payments))

        if monthly_inflow > 0:
            # Calculate Debt-to-Income Ratio (DTI) deterministically
            dti_ratio = float(monthly_debt / monthly_inflow * 100)
        else:
            dti_ratio = 100.0

        # NODE 2: Use-of-Proceeds Risk Narrative (The Storyteller)
        node_2_prompt = f"""
        Based on the loan justification provided by the customer and the categorized transaction data {request.loan_justification}, write a concise risk narrative assessing the use of proceeds. Consider factors such as:
        - Alignment of the loan justification with the customer's transaction history
        - Presence of any anomalous transactions that may indicate financial instability or risk
        - Overall financial behavior inferred from the transactions
        Return a risk narrative that highlights potential concerns or justifications for the loan application.
        """

        node_2_response = openai.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": node_2_prompt}]
        )

        node_2_risk_narrative = node_2_response.choices[0].message.content

        # NODE 3: Regulatory Compliance Check & KYC Alignment (The Gatekeeper)
        node_3_prompt = f"""
        Evaluate the following loan application for regulatory compliance and KYC alignment based on the provided information:
        - Debt-to-Income Ratio (DTI) must be under 45% (Applicant DTI is: {dti_ratio:.2f}%).
        - Loan Justification: {request.loan_justification}
        - Monthly Debt Payments: {request.monthly_debt_payments}
        - Extracted Transaction Data: {node_1_raw_string}

        Identify any potential compliance issues, red flags, or KYC concerns that may arise from the application. Consider factors such as:
        - Unusual transaction patterns or anomalies that may indicate money laundering, fraud, or financial distress
        - Inconsistencies between the loan justification and the customer's financial behavior
        - Any missing information or documentation that would be required for a thorough KYC review
        - Must Strictly contain the key-value pair "compliance_status" with a value of either "Passed basic criteria" or "Failed - [specific reason]"
        Provide a compliance status indicating whether the application meets basic regulatory criteria, and highlight any specific areas of concern that should be flagged for further review.
        Return the response in raw JSON format.
        """

        node_3_response = openai.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": node_3_prompt}]
        )

        node_3_compliance_status = node_3_response.choices[0].message.content

        # NODE 4: Underwriter Memorandum Generation (The Final Output)
        node_4_prompt = f"""
        You are a Senior Fintech Credit Analyst tasked with generating a comprehensive credit memorandum for a loan application. Based on the following information, create a detailed credit memo that includes:
        - Executive Summary: A brief overview of the loan application, including the purpose of the loan and key financial metrics.
        - Financial Analysis: An assessment of the applicant's financial health, including the calculated Debt-to-Income Ratio (DTI), categorized transaction data, and any identified anomalies.
        - Risk Assessment: An evaluation of the risks associated with the loan application, incorporating the risk narrative and compliance status.
        - Recommendation: A clear recommendation on whether to approve, deny, or request additional information for the loan application, along with a rationale for the decision.

        Information context:
        - DTI: {dti_ratio:.2f}%
        - Risk Narrative: {node_2_risk_narrative}
        - Compliance Status: {node_3_compliance_status}
        - Transactions: {node_1_raw_string}

        Ensure that the credit memorandum is well-structured, concise, and provides actionable insights for the underwriting team.
        """

        node_4_response = openai.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": node_4_prompt}]
        )

        node_4_credit_memo = node_4_response.choices[0].message.content

        # RETURN SYNTHESIZED DATA ASSET
        # FIX 2: Pass the parsed dictionary 'node_1_dict' to match PipeLineRequest validation
        return PipeLineRequest(
            application_id=request.application_id,
            calculated_dti=round(dti_ratio, 2),
            node_1_extracted_data=node_1_dict,
            node_2_risk_narrative=node_2_risk_narrative,
            node_3_compliance_status=node_3_compliance_status,
            node_4_credit_memo=node_4_credit_memo
        )

    except Exception as e:
        import traceback
        traceback.print_exc() # Help track downstream bugs in your log console
        raise HTTPException(status_code=500, detail=f"Error processing loan application: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)