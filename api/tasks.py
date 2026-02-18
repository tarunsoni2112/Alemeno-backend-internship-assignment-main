from celery import shared_task
import pandas as pd
from .models import Customer, Loan
import os

@shared_task
def ingest_customer_data():
    file_path = 'customer_data.xlsx'
    if not os.path.exists(file_path):
        print(f"File {file_path} not found.")
        return

    df = pd.read_excel(file_path)
    
    for _, row in df.iterrows():
        Customer.objects.update_or_create(
            customer_id=row['customer_id'],
            defaults={
                'first_name': row['first_name'],
                'last_name': row['last_name'],
                'phone_number': row['phone_number'],
                'monthly_salary': row['monthly_salary'],
                'approved_limit': row['approved_limit'],
                'current_debt': row.get('current_debt', 0), # 'get' in case column missing
                'age': row.get('age', None)
            }
        )
    print("Customer data ingestion complete.")

@shared_task
def ingest_loan_data():
    file_path = 'loan_data.xlsx'
    if not os.path.exists(file_path):
        print(f"File {file_path} not found.")
        return

    df = pd.read_excel(file_path)
    
    for _, row in df.iterrows():
        try:
            customer = Customer.objects.get(customer_id=row['customer_id'])
            
            Loan.objects.update_or_create(
                loan_id=row['loan_id'],
                defaults={
                    'customer': customer,
                    'loan_amount': row['loan_amount'],
                    'tenure': row['tenure'],
                    'interest_rate': row['interest_rate'],
                    'monthly_repayment': row['monthly_repayment'],
                    'emis_paid_on_time': row['EMIs paid on time'],
                    'start_date': row['start_date'],
                    'end_date': row['end_date'],
                    'status': 'APPROVED'
                }
            )
        except Customer.DoesNotExist:
            print(f"Customer {row['customer_id']} not found for loan {row['loan_id']}")
            
    print("Loan data ingestion complete.")
