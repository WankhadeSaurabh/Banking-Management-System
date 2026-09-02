from django.db import models

# Create your models here.
from banking.models import BankAccount
import uuid
from django.contrib.auth.models import User

class Transaction(models.Model):

    TRANSACTION_TYPES = [
        ('DEPOSIT', 'Deposit'),
        ('WITHDRAW', 'Withdraw'),
        ('TRANSFER', 'Transfer'),
        ('BILL_PAYMENT', 'Bill Payment'),
        ('CREDIT', 'Credit'),
        ('DEBIT', 'Debit'),
    ]

    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('SUCCESS', 'Success'),
        ('FAILED', 'Failed'),
        ('CANCELLED', 'Cancelled'),
    ]

    transaction_id = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False
    )

    account = models.ForeignKey(
        BankAccount,
        on_delete=models.CASCADE,
        related_name='transactions'
    )

    transaction_type = models.CharField(
        max_length=20,
        choices=TRANSACTION_TYPES
    )

    amount = models.DecimalField(
        max_digits=15,
        decimal_places=2
    )

    balance_after = models.DecimalField(
        max_digits=15,
        decimal_places=2
    )

    description = models.CharField(
        max_length=255,
        blank=True
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='SUCCESS'
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f"{self.transaction_id} - {self.transaction_type}"
    
    
class BillPayment(models.Model):

    BILL_TYPES = [
        ('ELECTRICITY', 'Electricity'),
        ('MOBILE', 'Mobile Recharge'),
        ('INTERNET', 'Internet'),
        ('WATER', 'Water'),
        ('DTH', 'DTH'),
    ]

    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('SUCCESS', 'Success'),
        ('FAILED', 'Failed'),
    ]

    payment_id = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False
    )

    account = models.ForeignKey(
        BankAccount,
        on_delete=models.CASCADE,
        related_name='bill_payments'
    )

    bill_type = models.CharField(
        max_length=20,
        choices=BILL_TYPES
    )

    customer_number = models.CharField(
        max_length=100
    )

    amount = models.DecimalField(
        max_digits=15,
        decimal_places=2
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='SUCCESS'
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f"{self.payment_id} - {self.bill_type}"

from django.db import models
from banking.models import BankAccount
import uuid


class Transaction(models.Model):

    TRANSACTION_TYPES = [
        ('DEPOSIT', 'Deposit'),
        ('WITHDRAW', 'Withdraw'),
        ('TRANSFER', 'Transfer'),
        ('BILL_PAYMENT', 'Bill Payment'),
        ('CREDIT', 'Credit'),
        ('DEBIT', 'Debit'),
    ]

    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('SUCCESS', 'Success'),
        ('FAILED', 'Failed'),
        ('CANCELLED', 'Cancelled'),
    ]

    transaction_id = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False
    )

    account = models.ForeignKey(
        BankAccount,
        on_delete=models.CASCADE,
        related_name='transactions'
    )

    transaction_type = models.CharField(
        max_length=20,
        choices=TRANSACTION_TYPES
    )

    amount = models.DecimalField(
        max_digits=15,
        decimal_places=2
    )

    balance_after = models.DecimalField(
        max_digits=15,
        decimal_places=2
    )

    description = models.CharField(
        max_length=255,
        blank=True
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='SUCCESS'
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f"{self.transaction_id} - {self.transaction_type}"