import json
import requests

# The local address where your FastAPI app is running
BASE_URL = "http://127.0.0.1:8000"

# Prepare the unstructured raw bank transaction data for testing
mock_loan_application = {
    "application_id": "CUST-1001",
    "monthly_debt_payments": 1500.00,
    "loan_justification": (
        "We need $25,000 to purchase manufacturing equipment and expand warehouse storage to fulfill a new vendor contract."
    ),
    "raw_bank_transactions": (
        "04/01 ACH Deposit Stripe Vendor Payout +$8500.00. "
        "04/02 Wire Transfer Outbound Landlord Rent -$2100.00. "
        "04/05 Online Transfer BillPay AWS Cloud -$450.00. "
        "04/15 ACH Deposit Stripe Vendor Payout +$4000.00. "
        "04/18 ATM Withdrawal Overdraft Fee -$35.00."
    )
}

print("Sending loan application triage request to the API...")

try:
    # Programmatically send the loan application triage request to the API
    response = requests.post(
        f"{BASE_URL}/api/v1/triage-load",
        headers={"Content-Type": "application/json", "Accept": "application/json"},
        json=mock_loan_application
    )

    # Handle the error and isolate the milestone
    if response.status_code == 200:
        print("API Response:")
        pipeline_output = response.json()
        print(json.dumps(pipeline_output, indent=2))

        print("\n===============================================================================")
        print(f"PIPELINE OUTPUT FOR APPLICATION {pipeline_output['application_id']}")
        print("\n===============================================================================")

        print("\nPython Deterministic Math Check:")
        print(f"Calculated Debt-to-Income Ratio: {pipeline_output['calculated_dti']}")

        print("\nPython Deterministic Math Check:")
        print(f"Calculated Debt-to-Income Ratio: {pipeline_output['calculated_dti']}")

        print("\nNode 1: Cleaned Structured Extract (LLM Data Parsing Check):")
        print(f"Extracted Data: {json.dumps(pipeline_output['node_1_extracted_data'], indent=4)}")

        print("\nNode 2: Risk Narrative Check:")
        print(f"{pipeline_output}")

        print("\nNode 3: Compliance Status Check:")
        print(f"Status: {pipeline_output['node_3_compliance_status']}")

        print("\n===============================================================================")
        print("Node 4: FINISHED ASSET - COMPREHENSIVE CREDIT MEMORANDUM")
        print("\n===============================================================================")
        print(pipeline_output['node_4_credit_memo'])
        print("\n===============================================================================")
    else:
        print(f"Error: Received status code {response.status_code}")
        print("Response content:")
        print(response.text)

except requests.exceptions.RequestException as e:
    print(f"Request failed: {e}")
