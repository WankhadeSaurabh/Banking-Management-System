from django.db import models

# Create your models here.
from django.contrib.auth.models import User
import random


def generate_account_number():
    return str(random.randint(100000000000, 999999999999))


class BankAccount(models.Model):

    ACCOUNT_TYPES = [
        ('SAVINGS', 'Savings Account'),
        ('CURRENT', 'Current Account'),
        ('FIXED', 'Fixed Deposit'),
        ('RECURRING', 'Recurring Deposit'),
    ]

    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('ACTIVE', 'Active'),
        ('REJECTED', 'Rejected'),
        ('BLOCKED', 'Blocked'),
        ('CLOSED', 'Closed'),
    ]

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='bank_accounts'
    )

    account_number = models.CharField(
        max_length=12,
        unique=True,
        editable=False
    )

    account_type = models.CharField(
        max_length=20,
        choices=ACCOUNT_TYPES
    )

    balance = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        default=0.00
    )

    ifsc_code = models.CharField(
        max_length=11
    )

    branch_name = models.CharField(
        max_length=100
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='PENDING'
    )

    opening_date = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def save(self, *args, **kwargs):

        if not self.account_number:
            account_number = generate_account_number()

            while BankAccount.objects.filter(
                account_number=account_number
            ).exists():
                account_number = generate_account_number()

            self.account_number = account_number

        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.account_number} - {self.get_account_type_display()}"

class Beneficiary(models.Model):

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="beneficiaries"
    )

    name = models.CharField(
        max_length=100
    )

    account_number = models.CharField(
        max_length=12
    )

    ifsc_code = models.CharField(
        max_length=11
    )

    bank_name = models.CharField(
        max_length=100
    )

    nickname = models.CharField(
        max_length=50,
        blank=True
    )

    is_active = models.BooleanField(
        default=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def __str__(self):
        return f"{self.name} - {self.account_number}"

def generate_card_number():
    return "".join(
        [str(random.randint(0, 9)) for _ in range(16)]
    )


def generate_cvv():
    return str(random.randint(100, 999))


class BankCard(models.Model):

    CARD_TYPES = [
        ("DEBIT", "Debit Card"),
        ("CREDIT", "Credit Card"),
    ]

    STATUS_CHOICES = [
        ("ACTIVE", "Active"),
        ("BLOCKED", "Blocked"),
        ("EXPIRED", "Expired"),
    ]

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="bank_cards"
    )

    account = models.ForeignKey(
        BankAccount,
        on_delete=models.CASCADE,
        related_name="cards"
    )

    card_number = models.CharField(
        max_length=16,
        unique=True,
        editable=False
    )

    card_type = models.CharField(
        max_length=10,
        choices=CARD_TYPES,
        default="DEBIT"
    )

    card_holder_name = models.CharField(
        max_length=100
    )

    expiry_date = models.DateField()

    cvv = models.CharField(
        max_length=3
    )

    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default="ACTIVE"
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def save(self, *args, **kwargs):

        if not self.card_number:

            card_number = generate_card_number()

            while BankCard.objects.filter(
                card_number=card_number
            ).exists():

                card_number = generate_card_number()

            self.card_number = card_number

        if not self.cvv:
            self.cvv = generate_cvv()

        super().save(*args, **kwargs)

    def __str__(self):

        return (
            f"{self.card_holder_name} - "
            f"{self.card_number[-4:]}"
        )

class NotificationSettings(models.Model):

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="notification_settings"
    )

    transaction_notifications = models.BooleanField(default=True)

    email_notifications = models.BooleanField(default=True)

    security_notifications = models.BooleanField(default=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username} - Notification Settings"

class SecuritySettings(models.Model):

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="security_settings"
    )

    login_alerts = models.BooleanField(default=True)

    card_security_alerts = models.BooleanField(default=True)

    transaction_alerts = models.BooleanField(default=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username} - Security Settings"