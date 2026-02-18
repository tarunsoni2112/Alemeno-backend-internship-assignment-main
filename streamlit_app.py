import streamlit as st
import requests
import json
import pandas as pd

# API Configuration
API_URL = "http://127.0.0.1:8000/api"

st.set_page_config(page_title="Credit Approval System", layout="wide")
st.title("Credit Approval System")

# Function to handle API calls safely
def make_api_call(method, endpoint, data=None):
    try:
        url = f"{API_URL}/{endpoint}"
        if method == "POST":
            response = requests.post(url, json=data)
        elif method == "GET":
            response = requests.get(url)
        
        if response.status_code == 200 or response.status_code == 201:
            return response.json(), None
        else:
            try:
                error = response.json()
            except:
                error = response.text
            return None, error
    except Exception as e:
        return None, str(e)

# Sidebar Navigation
choice = st.sidebar.selectbox("Select Action", ["Register Customer", "Check Eligibility", "Create Loan", "View Loan Details", "View Customer Loans"])

if choice == "Register Customer":
    st.header("Register New Customer")
    with st.form("register_form"):
        first_name = st.text_input("First Name")
        last_name = st.text_input("Last Name")
        age = st.number_input("Age", min_value=18, max_value=100)
        monthly_income = st.number_input("Monthly Income", min_value=0)
        phone_number = st.number_input("Phone Number", min_value=1000000000, max_value=9999999999, format="%d")
        
        submitted = st.form_submit_button("Register")
        
        if submitted:
            data = {
                "first_name": first_name,
                "last_name": last_name,
                "age": int(age),
                "monthly_income": int(monthly_income),
                "phone_number": int(phone_number)
            }
            
            with st.spinner("Registering..."):
                response, error = make_api_call("POST", "register", data)
                
            if response:
                st.success("Customer Registered Successfully!")
                st.json(response)
                st.info(f"Customer ID: {response.get('customer_id')}")
            else:
                st.error(f"Registration Failed: {error}")

elif choice == "Check Eligibility":
    st.header("Check Loan Eligibility")
    customer_id = st.number_input("Customer ID", min_value=1)
    loan_amount = st.number_input("Loan Amount", min_value=1000.0)
    interest_rate = st.number_input("Interest Rate (%)", min_value=0.0, step=0.1)
    tenure = st.number_input("Tenure (Months)", min_value=1)
    
    if st.button("Check Eligibility"):
        data = {
            "customer_id": int(customer_id),
            "loan_amount": float(loan_amount),
            "interest_rate": float(interest_rate),
            "tenure": int(tenure)
        }
        
        with st.spinner("Checking..."):
            response, error = make_api_call("POST", "check-eligibility", data)
            
        if response:
            if response.get("approval"):
                st.success("Loan Approved!")
                st.metric("Corrected Interest Rate", f"{response.get('corrected_interest_rate')}%")
                st.metric("Monthly Installment", f"{response.get('monthly_installment')}")
            else:
                st.error("Loan Not Approved based on credit score or salary criteria.")
            st.json(response)
        else:
            st.error(f"Check Failed: {error}")

elif choice == "Create Loan":
    st.header("Process New Loan")
    customer_id = st.number_input("Customer ID", min_value=1, key="loan_cust_id")
    loan_amount = st.number_input("Loan Amount", min_value=1000.0, key="loan_amt")
    interest_rate = st.number_input("Interest Rate (%)", min_value=0.0, step=0.1, key="loan_rate")
    tenure = st.number_input("Tenure (Months)", min_value=1, key="loan_tenure")
    
    if st.button("Create Loan"):
        data = {
            "customer_id": int(customer_id),
            "loan_amount": float(loan_amount),
            "interest_rate": float(interest_rate),
            "tenure": int(tenure)
        }
        
        with st.spinner("Processing Loan..."):
            response, error = make_api_call("POST", "create-loan", data)
            
        if response:
            if response.get("loan_approved"):
                st.success(f"Loan Created Successfully! Loan ID: {response.get('loan_id')}")
            else:
                st.warning(f"Loan Application Rejected: {response.get('message')}")
            st.json(response)
        else:
            st.error(f"Process Failed: {error}")

elif choice == "View Loan Details":
    st.header("View Loan Details")
    loan_id = st.number_input("Loan ID", min_value=1)
    
    if st.button("Get Details"):
        with st.spinner("Fetching..."):
            response, error = make_api_call("GET", f"view-loan/{int(loan_id)}")
            
        if response:
            st.subheader("Loan Information")
            st.json(response)
            
            cust = response.get('customer', {})
            st.subheader("Customer Information")
            st.write(f"**Name:** {cust.get('first_name')} {cust.get('last_name')}")
            st.write(f"**Phone:** {cust.get('phone_number')}")
            st.write(f"**Age:** {cust.get('age')}")
        else:
            st.error(f"Fetch Failed: {error}")

elif choice == "View Customer Loans":
    st.header("View All Loans for Customer")
    customer_id = st.number_input("Customer ID", min_value=1)
    
    if st.button("Fetch Loans"):
        with st.spinner("Fetching..."):
            response, error = make_api_call("GET", f"view-loans/{int(customer_id)}")
            
        if response is not None: # Response is a list
            if len(response) > 0:
                st.write(f"Found {len(response)} loans.")
                df = pd.DataFrame(response)
                st.dataframe(df)
            else:
                st.info("No loans found for this customer.")
        else:
             st.error(f"Fetch Failed: {error}")
