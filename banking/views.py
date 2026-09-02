from django.shortcuts import render, redirect
from django.db import models, transaction as db_transaction
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from decimal import Decimal

from .forms import CreateAccountForm, FundTransferForm
from .models import BankAccount, Beneficiary, BankCard
from accounts.models import CustomerProfile

from transactions.models import Transaction

from django.contrib.auth import authenticate
from .forms import ProfileForm


from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth import update_session_auth_hash
from django.contrib import messages

from .models import NotificationSettings, SecuritySettings
from .forms import NotificationSettingsForm

from .forms import (
    CreateAccountForm,
    FundTransferForm,
    NotificationSettingsForm,
    SecuritySettingsForm,
)

@login_required
def dashboard_view(request):

    # --------------------------------
    # LOGGED-IN USER'S BANK ACCOUNTS
    # --------------------------------

    accounts = BankAccount.objects.filter(
        user=request.user
    ).order_by("-opening_date")


    # --------------------------------
    # TOTAL BALANCE
    # --------------------------------

    total_balance = sum(
        account.balance for account in accounts
    )


    # --------------------------------
    # ACCOUNT TYPE BALANCES
    # --------------------------------

    savings_balance = sum(
        account.balance
        for account in accounts
        if account.account_type == "SAVINGS"
    )

    current_balance = sum(
        account.balance
        for account in accounts
        if account.account_type == "CURRENT"
    )

    fixed_balance = sum(
        account.balance
        for account in accounts
        if account.account_type == "FIXED"
    )

    recurring_balance = sum(
        account.balance
        for account in accounts
        if account.account_type == "RECURRING"
    )


    # --------------------------------
    # ACCOUNT COUNT
    # --------------------------------

    account_count = accounts.filter(
        status="ACTIVE"
    ).count()


    # --------------------------------
    # RECENT TRANSACTIONS
    # --------------------------------

    recent_transactions = Transaction.objects.filter(
        account__user=request.user
    ).select_related(
        "account"
    ).order_by(
        "-created_at"
    )[:5]


    # --------------------------------
    # BENEFICIARY COUNT
    # --------------------------------

    beneficiary_count = Beneficiary.objects.filter(
        user=request.user
    ).count()


    # --------------------------------
    # SEND DATA TO DASHBOARD
    # --------------------------------

    context = {

        "accounts": accounts,

        "total_balance": total_balance,

        "savings_balance": savings_balance,

        "current_balance": current_balance,

        "fixed_balance": fixed_balance,

        "recurring_balance": recurring_balance,

        "account_count": account_count,

        "recent_transactions": recent_transactions,

        "beneficiary_count": beneficiary_count,
    }


    return render(
        request,
        "banking/dashboard/dashboard.html",
        context
    )


# ==========================================
# CREATE BANK ACCOUNT
# ==========================================

@login_required
def create_account_view(request):

    if request.method == "POST":

        form = CreateAccountForm(request.POST)

        if form.is_valid():

            account = form.save(commit=False)

            # Logged-in user
            account.user = request.user

            account.save()

            messages.success(
                request,
                "Bank account created successfully!"
            )

            return redirect("dashboard")

    else:

        form = CreateAccountForm()


    return render(
        request,
        "banking/accounts/create_account.html",
        {
            "form": form
        }
    )


# ==========================================
# MY ACCOUNTS
# ==========================================

@login_required
def my_accounts_view(request):

    accounts = BankAccount.objects.filter(
        user=request.user
    ).order_by("-opening_date")


    return render(
        request,
        "banking/accounts/my_accounts.html",
        {
            "accounts": accounts
        }
    )

# ==========================================
# FUND TRANSFER
# ==========================================

@login_required
def fund_transfer_view(request):

    form = FundTransferForm(
        request.user,
        request.POST or None
    )

    accounts = BankAccount.objects.filter(
        user=request.user,
        status="ACTIVE"
    )

    beneficiaries = Beneficiary.objects.filter(
        user=request.user,
        is_active=True
    ).order_by("-created_at")

    recent_beneficiaries = beneficiaries[:5]

    # Daily transfer calculation
    from django.utils import timezone

    today = timezone.localdate()

    used_today = (
        Transaction.objects.filter(
            account__user=request.user,
            transaction_type="TRANSFER",
            status="SUCCESS",
            created_at__date=today
        ).aggregate(
            total=models.Sum("amount")
        )["total"] or Decimal("0.00")
    )

    daily_limit = Decimal("100000.00")

    remaining_limit = daily_limit - used_today

    if remaining_limit < 0:
        remaining_limit = Decimal("0.00")

    if request.method == "POST" and form.is_valid():

        source_account = form.cleaned_data["from_account"]
        beneficiary = form.cleaned_data["beneficiary"]
        amount = form.cleaned_data["amount"]
        remarks = form.cleaned_data["remarks"]

        # Security check
        if source_account.user != request.user:

            messages.error(
                request,
                "Invalid source account."
            )

            return redirect("fund_transfer")

        # Balance check
        if amount > source_account.balance:

            messages.error(
                request,
                "Insufficient balance."
            )

            return redirect("fund_transfer")

        # Daily limit check
        if used_today + amount > daily_limit:

            messages.error(
                request,
                "Daily transfer limit exceeded."
            )

            return redirect("fund_transfer")

        # Receiver account
        try:

            receiver_account = BankAccount.objects.get(
                account_number=beneficiary.account_number,
                status="ACTIVE"
            )

        except BankAccount.DoesNotExist:

            messages.error(
                request,
                "Beneficiary bank account is not active or does not exist."
            )

            return redirect("fund_transfer")

        # Prevent self transfer
        if receiver_account.id == source_account.id:

            messages.error(
                request,
                "You cannot transfer money to your own account."
            )

            return redirect("fund_transfer")

        # ==================================
        # ACTUAL MONEY TRANSFER
        # ==================================

        with db_transaction.atomic():

            source_account.balance -= amount
            receiver_account.balance += amount

            source_account.save(
                update_fields=["balance", "updated_at"]
            )

            receiver_account.save(
                update_fields=["balance", "updated_at"]
            )

            # Sender transaction
            Transaction.objects.create(
                account=source_account,
                transaction_type="TRANSFER",
                amount=amount,
                balance_after=source_account.balance,
                description=(
                    f"Fund Transfer to {beneficiary.name}"
                    + (
                        f" - {remarks}"
                        if remarks
                        else ""
                    )
                ),
                status="SUCCESS"
            )

            # Receiver transaction
            Transaction.objects.create(
                account=receiver_account,
                transaction_type="CREDIT",
                amount=amount,
                balance_after=receiver_account.balance,
                description=(
                    f"Received from "
                    f"{request.user.get_full_name() or request.user.username}"
                ),
                status="SUCCESS"
            )

        messages.success(
            request,
            f"₹{amount:,.2f} transferred successfully to {beneficiary.name}."
        )

        return redirect("fund_transfer")

    context = {
        "form": form,
        "accounts": accounts,
        "beneficiaries": beneficiaries,
        "recent_beneficiaries": recent_beneficiaries,
        "daily_limit": daily_limit,
        "used_today": used_today,
        "remaining_limit": remaining_limit,
    }

    return render(
        request,
        "banking/transactions/fund_transfer.html",
        context
    )
@login_required
def beneficiaries_view(request):

    beneficiaries = Beneficiary.objects.filter(
        user=request.user,
        is_active=True
    ).order_by("-created_at")

    within_bank_count = 0
    other_bank_count = 0

    for beneficiary in beneficiaries:

        if beneficiary.bank_name == "SecureBank":
            within_bank_count += 1
        else:
            other_bank_count += 1

    return render(
        request,
        "banking/transactions/beneficiaries.html",
        {
            "beneficiaries": beneficiaries,
            "within_bank_count": within_bank_count,
            "other_bank_count": other_bank_count,
        }
    )

@login_required
def add_beneficiary_view(request):

    if request.method == "POST":

        name = request.POST.get("name", "").strip()
        account_number = request.POST.get("account_number", "").strip()
        ifsc_code = request.POST.get("ifsc_code", "").strip()
        bank_name = request.POST.get("bank_name", "").strip()
        nickname = request.POST.get("nickname", "").strip()

        # Required fields validation
        if not name or not account_number or not bank_name:

            messages.error(
                request,
                "Please fill all required fields."
            )

            return render(
                request,
                "banking/transactions/add_beneficiary.html"
            )

        # Check account number
        receiver_account = BankAccount.objects.filter(
            account_number=account_number,
            status="ACTIVE"
        ).first()

        if receiver_account is None:

            messages.error(
                request,
                "Active bank account not found."
            )

            return render(
                request,
                "banking/transactions/add_beneficiary.html"
            )

        # Check duplicate beneficiary
        if Beneficiary.objects.filter(
            user=request.user,
            account_number=account_number
        ).exists():

            messages.error(
                request,
                "This beneficiary is already added."
            )

            return render(
                request,
                "banking/transactions/add_beneficiary.html"
            )

        # Create beneficiary
        Beneficiary.objects.create(
            user=request.user,
            name=name,
            account_number=account_number,
            ifsc_code=ifsc_code,
            bank_name=bank_name,
            nickname=nickname,
            is_active=True
        )

        messages.success(
            request,
            "Beneficiary added successfully."
        )

        return redirect("beneficiaries")

    return render(
        request,
        "banking/transactions/add_beneficiary.html"
    )

@login_required
def view_statement_view(request):

    transactions = Transaction.objects.filter(
        account__user=request.user,
        status="SUCCESS"
    ).order_by("-created_at")

    credit_count = transactions.filter(
        transaction_type__in=["CREDIT", "DEPOSIT"]
    ).count()

    debit_count = transactions.filter(
        transaction_type__in=[
            "WITHDRAW",
            "TRANSFER",
            "BILL_PAYMENT"
        ]
    ).count()

    return render(
        request,
        "banking/transactions/view_statement.html",
        {
            "transactions": transactions,
            "credit_count": credit_count,
            "debit_count": debit_count,
        }
    )

@login_required
def cards_view(request):

    cards = BankCard.objects.filter(
        user=request.user
    ).order_by("-created_at")

    return render(
        request,
        "banking/cards/cards.html",
        {
            "cards": cards,
        }
    )
@login_required
def add_card_view(request):

    accounts = BankAccount.objects.filter(
        user=request.user,
        status="ACTIVE"
    )

    if request.method == "POST":

        account_id = request.POST.get("account")
        card_type = request.POST.get("card_type")
        card_holder_name = request.POST.get("card_holder_name")
        expiry_date = request.POST.get("expiry_date")

        account = accounts.filter(
            id=account_id
        ).first()

        if not account:
            messages.error(
                request,
                "Please select a valid active account."
            )
            return redirect("add_card")

        if not card_holder_name:
            messages.error(
                request,
                "Card holder name is required."
            )
            return redirect("add_card")

        if not expiry_date:
            messages.error(
                request,
                "Expiry date is required."
            )
            return redirect("add_card")

        # Check existing active card
        if BankCard.objects.filter(
            user=request.user,
            account=account,
            status="ACTIVE"
        ).exists():

            messages.error(
                request,
                "You already have an active card for this account."
            )
            return redirect("add_card")

        BankCard.objects.create(
            user=request.user,
            account=account,
            card_type=card_type,
            card_holder_name=card_holder_name,
            expiry_date=expiry_date
        )

        messages.success(
            request,
            "Your card has been created successfully."
        )

        return redirect("cards")

    return render(
        request,
        "banking/cards/add_card.html",
        {
            "accounts": accounts
        }
    )

@login_required
def verify_card_password_view(request, card_id):

    card = BankCard.objects.filter(
        id=card_id,
        user=request.user
    ).first()

    if card is None:
        messages.error(request, "Card not found.")
        return redirect("cards")

    if request.method == "POST":

        password = request.POST.get("password", "")

        user = authenticate(
            username=request.user.username,
            password=password
        )

        if user is not None:

            request.session[f"card_verified_{card_id}"] = True

            return redirect(
                "view_card",
                card_id=card_id
            )

        messages.error(
            request,
            "Incorrect password."
        )

    return render(
        request,
        "banking/cards/card_password.html",
        {
            "card": card
        }
    )
@login_required
def view_card_view(request, card_id):

    card = BankCard.objects.filter(
        id=card_id,
        user=request.user
    ).first()

    if card is None:
        messages.error(request, "Card not found.")
        return redirect("cards")

    verified = request.session.get(
        f"card_verified_{card_id}",
        False
    )

    if not verified:

        return redirect(
            "verify_card_password",
            card_id=card_id
        )

    return render(
        request,
        "banking/cards/view_card.html",
        {
            "card": card
        }
    )
@login_required
def block_card_view(request, card_id):

    card = BankCard.objects.filter(
        id=card_id,
        user=request.user
    ).first()

    if card is None:
        messages.error(request, "Card not found.")
        return redirect("cards")

    if card.status == "ACTIVE":

        card.status = "BLOCKED"
        card.save()

        messages.success(
            request,
            "Your card has been blocked successfully."
        )

    else:

        messages.warning(
            request,
            "This card cannot be blocked."
        )

    return redirect("cards")

@login_required
def activate_card_view(request, card_id):

    card = BankCard.objects.filter(
        id=card_id,
        user=request.user
    ).first()

    if card is None:
        messages.error(request, "Card not found.")
        return redirect("cards")

    if card.status == "BLOCKED":

        card.status = "ACTIVE"
        card.save()

        messages.success(
            request,
            "Your card has been activated successfully."
        )

    else:

        messages.warning(
            request,
            "This card cannot be activated."
        )

    return redirect("cards")



@login_required
def profile_view(request):

    profile, created = CustomerProfile.objects.get_or_create(
        user=request.user
    )

    if request.method == "POST":

        form = ProfileForm(
            request.user,
            request.POST,
            request.FILES,
            instance=profile
        )

        if form.is_valid():

            form.save()

            messages.success(
                request,
                "Profile updated successfully."
            )

            return redirect("profile")

    else:

        form = ProfileForm(
            request.user,
            instance=profile
        )

    return render(
        request,
        "banking/profile/profile.html",
        {
            "profile": profile,
            "form": form,
            "edit_mode": request.GET.get("edit") == "1",
        }
    )

@login_required
def change_password_view(request):

    if request.method == "POST":

        form = PasswordChangeForm(
            request.user,
            request.POST
        )

        if form.is_valid():

            user = form.save()

            update_session_auth_hash(
                request,
                user
            )

            messages.success(
                request,
                "Your password has been changed successfully."
            )

            return redirect("profile")

    else:

        form = PasswordChangeForm(
            request.user
        )

    return render(
        request,
        "banking/profile/change_password.html",
        {
            "form": form
        }
    )

@login_required
def settings_view(request):

    return render(
        request,
        "banking/settings/settings.html"
    )

@login_required
def notification_settings_view(request):

    settings, created = NotificationSettings.objects.get_or_create(
        user=request.user
    )

    if request.method == "POST":

        form = NotificationSettingsForm(
            request.POST,
            instance=settings
        )

        if form.is_valid():

            form.save()

            messages.success(
                request,
                "Notification settings updated successfully."
            )

            return redirect("notification_settings")

    else:

        form = NotificationSettingsForm(
            instance=settings
        )

    return render(
        request,
        "banking/settings/notifications.html",
        {
            "form": form
        }
    )
@login_required
def security_settings_view(request):

    settings, created = SecuritySettings.objects.get_or_create(
        user=request.user
    )

    if request.method == "POST":

        form = SecuritySettingsForm(
            request.POST,
            instance=settings
        )

        if form.is_valid():

            form.save()

            messages.success(
                request,
                "Security settings updated successfully."
            )

            return redirect("security_settings")

    else:

        form = SecuritySettingsForm(
            instance=settings
        )

    return render(
        request,
        "banking/settings/security.html",
        {
            "form": form
        }
    )