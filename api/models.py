from django.db import models

class Customer(models.Model):
    customer_id = models.AutoField(primary_key=True) # Assuming we let DB handle ID or we can insert explicit IDs
    # If we need to preserve IDs from Excel, we should allow explicit setting.
    # The excel has customer_id as integer.
    
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    phone_number = models.BigIntegerField() # phone numbers can be large
    monthly_salary = models.IntegerField()
    approved_limit = models.IntegerField(null=True, blank=True)
    current_debt = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    
    # Store age as well since it is in response body logic
    age = models.IntegerField(null=True, blank=True)

    def __str__(self):
        return f"{self.first_name} {self.last_name}"

class Loan(models.Model):
    loan_id = models.AutoField(primary_key=True)
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='loans')
    loan_amount = models.DecimalField(max_digits=12, decimal_places=2)
    tenure = models.IntegerField() # in months
    interest_rate = models.DecimalField(max_digits=5, decimal_places=2)
    monthly_repayment = models.DecimalField(max_digits=12, decimal_places=2)
    emis_paid_on_time = models.IntegerField(default=0)
    start_date = models.DateField()
    end_date = models.DateField()
    
    # Additional fields implicitly required
    status = models.CharField(max_length=20, default='APPROVED') # All historical loans are likely approved.
    # New loans can be REJECTED but then maybe not stored or stored with status.
    
    def __str__(self):
        return f"Loan {self.loan_id} for {self.customer}"
