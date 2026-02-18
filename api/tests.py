from rest_framework.test import APITestCase
from rest_framework import status
from django.urls import reverse
from .models import Customer, Loan
from decimal import Decimal
from datetime import date, timedelta

class CreditSystemTests(APITestCase):
    def setUp(self):
        # Create a sample customer
        self.customer = Customer.objects.create(
            first_name="John",
            last_name="Doe",
            phone_number=1234567890,
            monthly_salary=50000,
            approved_limit=1800000, # 36 * 50k
            current_debt=0,
            age=30
        )
        self.register_url = reverse('register')
        self.check_eligibility_url = reverse('check-eligibility')
        self.create_loan_url = reverse('create-loan')

    def test_register_customer(self):
        """
        Ensure we can register a new customer and approved_limit is calculated correctly.
        """
        data = {
            "first_name": "Jane",
            "last_name": "Doe",
            "age": 25,
            "monthly_income": 100000,
            "phone_number": 9876543210
        }
        response = self.client.post(self.register_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['name'], "Jane Doe")
        # 36 * 100,000 = 3,600,000. Rounded to nearest lakh is 3,600,000.
        self.assertEqual(response.data['approved_limit'], 3600000)

    def test_check_eligibility_approved(self):
        """
        Test eligibility for a good credit score scenario (new user default).
        """
        data = {
            "customer_id": self.customer.customer_id,
            "loan_amount": 100000,
            "interest_rate": 12.0,
            "tenure": 12
        }
        # New user has 0 loans, so credit score calc:
        # loans.exists() is False -> returns 50.
        # Score 50: 50 > score > 30 -> Approve with interest > 12%
        # Request is 12.0. Logic: if interest_rate > 12: approve. Else correct to 12?
        # My logic:
        # elif 50 >= credit_score > 30:
        #    if interest_rate > 12: approval = True
        #    else: approval = True; corrected = 12.0
        # So 12.0 should be corrected to 12.0? Or is it > 12 vs >= 12? 
        # Code says: if interest_rate > 12. 12 is not > 12. So enters else.
        # Else: approval = True, corrected = 12.0.
        
        response = self.client.post(self.check_eligibility_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['approval'])
        self.assertEqual(float(response.data['corrected_interest_rate']), 12.0)

    def test_create_loan(self):
        """
        Test creating a loan.
        """
        data = {
            "customer_id": self.customer.customer_id,
            "loan_amount": 50000,
            "interest_rate": 15.0, # > 12, so should be accepted as is for score 50 (actually score is 50, so range 30-50)
            "tenure": 12
        }
        response = self.client.post(self.create_loan_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['loan_approved'])
        self.assertIsNotNone(response.data['loan_id'])
        
        # Verify loan exists in DB
        self.assertTrue(Loan.objects.filter(loan_id=response.data['loan_id']).exists())

    def test_high_debt_rejection(self):
        """
        Test rejection if current EMIs > 50% of salary.
        """
        # Create a massive loan first
        Loan.objects.create(
            customer=self.customer,
            loan_amount=1000000,
            tenure=10,
            interest_rate=10,
            monthly_repayment=40000, # 40k > 50% of 50k (25k)
            emis_paid_on_time=0,
            start_date=date.today(),
            end_date=date.today() + timedelta(days=365)
        )
        
        data = {
            "customer_id": self.customer.customer_id,
            "loan_amount": 10000,
            "interest_rate": 20.0,
            "tenure": 12
        }
        response = self.client.post(self.check_eligibility_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertFalse(response.data['approval'])

    def test_view_loan_details(self):
        loan = Loan.objects.create(
            customer=self.customer,
            loan_amount=20000,
            tenure=12,
            interest_rate=10,
            monthly_repayment=2000,
            emis_paid_on_time=0,
            start_date=date.today(),
            end_date=date.today() + timedelta(days=365)
        )
        url = reverse('view-loan', args=[loan.loan_id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['loan_id'], loan.loan_id)
        self.assertEqual(response.data['customer']['first_name'], "John")
