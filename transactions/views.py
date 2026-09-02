from decimal import Decimal, InvalidOperation

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import render, redirect

from banking.models import BankAccount
from .models import Transaction
from .forms import BillPaymentForm
from .models import BillPayment, Transaction
from banking.models import Beneficiary
from banking.models import BankAccount, Beneficiary
from .forms import FundTransferForm

@login_required
def transaction_history(request):

    accounts = BankAccount.objects.filter(
        user=request.user
    )

    transactions = Transaction.objects.filter(
        account__in=accounts
    ).order_by("-created_at")

    return render(
        request,
        "banking/transactions/transaction_history.html",
        {
            "transactions": transactions,
        }
    )





@login_required
def deposit(request):

    accounts = BankAccount.objects.filter(
        user=request.user,
        status='ACTIVE'
    )

    if request.method == 'POST':

        account_id = request.POST.get('account')
        amount = request.POST.get('amount')
        description = request.POST.get('description', '').strip()

        if not account_id:
            messages.error(request, 'Please select an account.')
            return redirect('deposit')

        if not amount:
            messages.error(request, 'Please enter deposit amount.')
            return redirect('deposit')

        try:
            amount = Decimal(amount)

        except (InvalidOperation, ValueError):
            messages.error(request, 'Please enter a valid amount.')
            return redirect('deposit')

        if amount <= Decimal('0'):
            messages.error(
                request,
                'Deposit amount must be greater than zero.'
            )
            return redirect('deposit')

        try:

            with transaction.atomic():

                account = BankAccount.objects.get(
                    id=account_id,
                    user=request.user,
                    status='ACTIVE'
                )

                # Add money to account
                account.balance += amount
                account.save(update_fields=['balance'])

                # Create transaction record
                Transaction.objects.create(
                    account=account,
                    transaction_type='DEPOSIT',
                    amount=amount,
                    balance_after=account.balance,
                    description=description or 'Cash Deposit',
                    status='SUCCESS'
                )

            messages.success(
                request,
                f'₹{amount:.2f} deposited successfully.'
            )

        except BankAccount.DoesNotExist:

            messages.error(
                request,
                'Selected account is invalid.'
            )

        return redirect('deposit')

    return render(
        request,
        'banking/transactions/deposit.html',
        {
            'accounts': accounts,
        }
    )

@login_required
def withdraw(request):

    accounts = BankAccount.objects.filter(
        user=request.user,
        status='ACTIVE'
    )

    if request.method == 'POST':

        account_id = request.POST.get('account')
        amount = request.POST.get('amount')
        description = request.POST.get('description', '').strip()

        if not account_id:
            messages.error(request, 'Please select an account.')
            return redirect('withdraw')

        if not amount:
            messages.error(request, 'Please enter withdrawal amount.')
            return redirect('withdraw')

        try:
            amount = Decimal(amount)

        except (InvalidOperation, ValueError):
            messages.error(request, 'Please enter a valid amount.')
            return redirect('withdraw')

        if amount <= Decimal('0'):
            messages.error(
                request,
                'Withdrawal amount must be greater than zero.'
            )
            return redirect('withdraw')

        try:

            with transaction.atomic():

                account = BankAccount.objects.get(
                    id=account_id,
                    user=request.user,
                    status='ACTIVE'
                )

                # Check balance
                if account.balance < amount:

                    messages.error(
                        request,
                        'Insufficient balance.'
                    )

                    return redirect('withdraw')

                # Deduct money
                account.balance -= amount
                account.save(update_fields=['balance'])

                # Create transaction record
                Transaction.objects.create(
                    account=account,
                    transaction_type='WITHDRAW',
                    amount=amount,
                    balance_after=account.balance,
                    description=description or 'Cash Withdrawal',
                    status='SUCCESS'
                )

            messages.success(
                request,
                f'₹{amount:.2f} withdrawn successfully.'
            )

        except BankAccount.DoesNotExist:

            messages.error(
                request,
                'Selected account is invalid.'
            )

        return redirect('withdraw')

    return render(
        request,
        'banking/transactions/withdraw.html',
        {
            'accounts': accounts,
        }
    )


@login_required
def bill_payment(request):

    accounts = BankAccount.objects.filter(
        user=request.user,
        status="ACTIVE"
    )

    if request.method == "POST":

        form = BillPaymentForm(
            request.user,
            request.POST
        )

        if form.is_valid():

            account = form.cleaned_data["account"]
            bill_type = form.cleaned_data["bill_type"]
            consumer_number = form.cleaned_data["consumer_number"]
            amount = form.cleaned_data["amount"]
            remarks = form.cleaned_data["remarks"]

            # Security check
            if account.user != request.user:

                messages.error(
                    request,
                    "Invalid account selected."
                )

                return redirect("bill_payment")

            # Balance check
            if account.balance < amount:

                messages.error(
                    request,
                    "Insufficient balance."
                )

                return redirect("bill_payment")

            # Deduct amount
            account.balance -= amount

            account.save(
                update_fields=["balance", "updated_at"]
            )

            # Create transaction
            Transaction.objects.create(
                account=account,
                transaction_type="BILL_PAYMENT",
                amount=amount,
                balance_after=account.balance,
                description=(
                    f"{bill_type} Bill Payment - "
                    f"{consumer_number}"
                    + (
                        f" - {remarks}"
                        if remarks
                        else ""
                    )
                ),
                status="SUCCESS"
            )

            messages.success(
                request,
                "Bill payment successful."
            )

            return redirect("bill_payment")

        else:

            print("BILL PAYMENT FORM ERRORS:")
            print(form.errors)

    else:

        form = BillPaymentForm(
            request.user
        )

    return render(
        request,
        "banking/transactions/bill_payment.html",
        {
            "form": form,
            "accounts": accounts,
        }
    )