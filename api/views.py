from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Customer, Loan
from .serializers import CustomerSerializer, LoanSerializer, EligibilityCheckSerializer, CreateLoanSerializer
from .utils import calculate_credit_score, calculate_monthly_installment
from datetime import date, timedelta
from decimal import Decimal
import math

class RegisterView(APIView):
    def post(self, request):
        data = request.data
        monthly_salary = data.get('monthly_income')
        if not monthly_salary:
             return Response({"error": "monthly_income is required"}, status=status.HTTP_400_BAD_REQUEST)
             
        limit = 36 * monthly_salary
        # Round to nearest lakh
        approved_limit = round(limit / 100000) * 100000
        
        customer_data = {
            'first_name': data.get('first_name'),
            'last_name': data.get('last_name'),
            'age': data.get('age'),
            'monthly_salary': monthly_salary,
            'phone_number': data.get('phone_number'),
            'approved_limit': approved_limit,
            'current_debt': 0
        }
        
        serializer = CustomerSerializer(data=customer_data)
        if serializer.is_valid():
            customer = serializer.save()
            response_data = {
                'customer_id': customer.customer_id,
                'name': f"{customer.first_name} {customer.last_name}",
                'age': customer.age,
                'monthly_income': customer.monthly_salary,
                'approved_limit': customer.approved_limit,
                'phone_number': customer.phone_number
            }
            return Response(response_data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class CheckEligibilityView(APIView):
    def post(self, request):
        serializer = EligibilityCheckSerializer(data=request.data)
        if not serializer.is_valid():
             return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        data = serializer.validated_data
        customer_id = data['customer_id']
        loan_amount = data['loan_amount']
        interest_rate = data['interest_rate']
        tenure = data['tenure']
        
        try:
            customer = Customer.objects.get(pk=customer_id)
        except Customer.DoesNotExist:
            return Response({"error": "Customer not found"}, status=status.HTTP_404_NOT_FOUND)
            
        credit_score = calculate_credit_score(customer_id)
        
        approval = False
        corrected_interest_rate = interest_rate
        
        if credit_score > 50:
            approval = True
        elif 30 < credit_score <= 50:
            if interest_rate > 12:
                approval = True
            else:
                approval = True
                corrected_interest_rate = 12.0
        elif 10 < credit_score <= 30:
            if interest_rate > 16:
                approval = True
            else:
                approval = True
                corrected_interest_rate = 16.0
        else:
            approval = False
            
        # Check current EMIs vs Salary
        loans = Loan.objects.filter(customer=customer, end_date__gte=date.today())
        current_emis_sum = sum(l.monthly_repayment for l in loans)
        
        if current_emis_sum > (customer.monthly_salary * 0.5):
            approval = False
            
        monthly_installment = calculate_monthly_installment(float(loan_amount), float(corrected_interest_rate), tenure)
        
        return Response({
            "customer_id": customer_id,
            "approval": approval,
            "interest_rate": interest_rate,
            "corrected_interest_rate": corrected_interest_rate,
            "tenure": tenure,
            "monthly_installment": monthly_installment
        })

class CreateLoanView(APIView):
    def post(self, request):
        serializer = CreateLoanSerializer(data=request.data)
        if not serializer.is_valid():
             return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        data = serializer.validated_data
        customer_id = data['customer_id']
        loan_amount = data['loan_amount']
        interest_rate = data['interest_rate']
        tenure = data['tenure']
        
        try:
            customer = Customer.objects.get(pk=customer_id)
        except Customer.DoesNotExist:
            return Response({"error": "Customer not found"}, status=status.HTTP_404_NOT_FOUND)
            
        credit_score = calculate_credit_score(customer_id)
        
        approval = False
        corrected_interest_rate = interest_rate
        
        if credit_score > 50:
            approval = True
        elif 50 >= credit_score > 30:
            if interest_rate > 12:
                approval = True
            else:
                approval = True
                corrected_interest_rate = 12.0
        elif 30 >= credit_score > 10:
            if interest_rate > 16:
                approval = True
            else:
                approval = True
                corrected_interest_rate = 16.0
        else:
            approval = False
            
        loans = Loan.objects.filter(customer=customer, end_date__gte=date.today())
        current_emis_sum = sum(l.monthly_repayment for l in loans)
        
        if current_emis_sum > (customer.monthly_salary * 0.5):
            approval = False
            
        message = "Loan approved" if approval else "Loan not approved based on credit score or salary limits."
        loan_id = None
        monthly_installment = calculate_monthly_installment(float(loan_amount), float(corrected_interest_rate), tenure)

        if approval:
            start_date = date.today()
            end_date = start_date + timedelta(days=30*tenure)
            
            loan = Loan.objects.create(
                customer=customer,
                loan_amount=loan_amount,
                tenure=tenure,
                interest_rate=corrected_interest_rate,
                monthly_repayment=monthly_installment,
                emis_paid_on_time=0,
                start_date=start_date,
                end_date=end_date,
                status='APPROVED'
            )
            loan_id = loan.loan_id
            
        return Response({
            "loan_id": loan_id,
            "customer_id": customer_id,
            "loan_approved": approval,
            "message": message,
            "monthly_installment": monthly_installment
        })

class ViewLoanView(APIView):
    def get(self, request, loan_id):
        try:
            loan = Loan.objects.get(pk=loan_id)
            customer = loan.customer
            customer_data = {
                "id": customer.customer_id,
                "first_name": customer.first_name,
                "last_name": customer.last_name,
                "phone_number": customer.phone_number,
                "age": customer.age
            }
            return Response({
                "loan_id": loan.loan_id,
                "customer": customer_data,
                "loan_amount": loan.loan_amount,
                "interest_rate": loan.interest_rate,
                "monthly_installment": loan.monthly_repayment,
                "tenure": loan.tenure
            })
        except Loan.DoesNotExist:
             return Response({"error": "Loan not found"}, status=status.HTTP_404_NOT_FOUND)

class ViewCustomerLoansView(APIView):
    def get(self, request, customer_id):
        loans = Loan.objects.filter(customer__pk=customer_id)
        response_data = []
        for loan in loans:
            # Calculate repayments left
            if loan.start_date:
                months_passed = (date.today().year - loan.start_date.year) * 12 + date.today().month - loan.start_date.month
                repayments_left = max(0, loan.tenure - months_passed)
            else:
                repayments_left = loan.tenure

            response_data.append({
                "loan_id": loan.loan_id,
                "loan_amount": loan.loan_amount,
                "interest_rate": loan.interest_rate,
                "monthly_installment": loan.monthly_repayment,
                "repayments_left": repayments_left
            })
        return Response(response_data)
