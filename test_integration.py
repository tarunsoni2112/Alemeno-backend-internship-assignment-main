import requests
import json

BASE_URL = "http://127.0.0.1:8000/api"

def run_tests():
    print("Running Integration Tests...")

    # 1. Register
    print("\n[1] Registering User...")
    user_data = {
        "first_name": "Test",
        "last_name": "User",
        "age": 25,
        "monthly_income": 60000,
        "phone_number": 9988776655
    }
    
    try:
        resp = requests.post(f"{BASE_URL}/register", json=user_data)
        if resp.status_code == 201:
            data = resp.json()
            customer_id = data['customer_id']
            print(f"Success: Created User ID {customer_id}")
            print(f"Approved Limit: {data['approved_limit']}")
        else:
            print(f"Failed: {resp.text}")
            return
    except Exception as e:
        print(f"Connection Error: {e}")
        return

    # 2. Check Eligibility
    print("\n[2] Checking Eligibility (50k Loan)...")
    loan_req = {
        "customer_id": customer_id,
        "loan_amount": 50000,
        "interest_rate": 12.0,
        "tenure": 12
    }
    
    resp = requests.post(f"{BASE_URL}/check-eligibility", json=loan_req)
    data = resp.json()
    print(f"Use Approval: {data.get('approval')}")
    print(f"Interest Rate: {data.get('corrected_interest_rate')}%")

    # 3. Create Loan
    print("\n[3] Creating Loan...")
    resp = requests.post(f"{BASE_URL}/create-loan", json=loan_req)
    if resp.status_code == 200:
        data = resp.json()
        if data.get('loan_approved'):
            print(f"Success: Loan ID {data.get('loan_id')} Created.")
        else:
            print("Loan Rejected.")
    else:
        print("Error creating loan.")

if __name__ == "__main__":
    run_tests()
