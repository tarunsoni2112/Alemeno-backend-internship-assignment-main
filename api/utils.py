from .models import Loan, Customer
from decimal import Decimal
from datetime import date

def calculate_credit_score(customer_id):
    customer = Customer.objects.get(pk=customer_id)
    loans = Loan.objects.filter(customer=customer)
    
    # Check if sum of current loans > approved limit
    current_loans = loans.filter(end_date__gte=date.today())
    total_current_debt = sum(l.loan_amount for l in current_loans) # rough approximation if we don't have outstanding balance tracked perfectly
    # Ideally current_debt on customer model should be used if accurate.
    # The prompt says "If sum of current loans of customer > approved limit of customer , credit score = 0"
    # "sum of current loans" likely means principal amount or remaining debt.
    # Let's use the customer.current_debt if updated, or calculate from loans.
    # Given the ingestion updates current_debt, let's trust it or re-sum.
    # We will trust customer.current_debt for now, but the prompt says "current loans".
    # Let's sum loan_amount of active loans for a stricter check as per prompt text.
    
    if total_current_debt > customer.approved_limit:
        return 0

    if not loans.exists():
        return 50 # Default score? Or 0? Let's say 50 for new users with income.

    # Calculate credit score components
    
    # 1. Past Loans paid on time
    total_emis_paid_perfectly = sum(l.emis_paid_on_time for l in loans)
    total_tenure_months = sum(l.tenure for l in loans)
    
    if total_tenure_months > 0:
        payment_ratio = (total_emis_paid_perfectly / total_tenure_months) * 100
    else:
        payment_ratio = 100

    # 2. Number of loans taken
    num_loans = loans.count()
    
    # 3. Current year activity
    current_year = date.today().year
    loans_this_year = loans.filter(start_date__year=current_year).count()
    
    # 4. Loan approved volume
    total_approved_volume = sum(l.loan_amount for l in loans)

    score = 0
    
    # Weighted score calculation
    score += min(payment_ratio * 0.5, 50)
    
    if num_loans > 5:
        score += 20
    elif num_loans > 3:
        score += 15
    elif num_loans > 0:
        score += 10
        
    if loans_this_year > 0:
        score += 10
        
    if total_approved_volume > 10000000:
        score += 20
    elif total_approved_volume > 5000000:
        score += 15
    elif total_approved_volume > 100000:
        score += 10
    else:
        score += 5

    return min(int(score), 100)

def calculate_monthly_installment(principal, rate, tenure_months):
    # Compound interest based EMI?
    # Prompt says: "Use compound interest scheme for calculation of monthly interest."
    # Standard EMI formula: E = P * r * (1+r)^n / ((1+r)^n - 1)
    # where r is monthly interest rate.
    
    if rate == 0:
        return principal / tenure_months
        
    r = (rate / 100) / 12 # Monthly rate
    n = tenure_months
    
    try:
        emi = principal * r * ((1 + r)**n) / (((1 + r)**n) - 1)
        return round(emi, 2)
    except ZeroDivisionError:
        return 0
