from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from .forms import RegisterForm


from banking.models import BankAccount, Beneficiary
from transactions.models import Transaction

# =========================
# HOME
# =========================

def home_view(request):
    return render(request, "banking/home.html")


# =========================
# REGISTER
# =========================

def register_view(request):

    if request.user.is_authenticated:
        return redirect("dashboard")

    if request.method == "POST":

        form = RegisterForm(request.POST)

        if form.is_valid():

            user = form.save(commit=False)

            full_name = form.cleaned_data["full_name"]

            name_parts = full_name.split(" ", 1)

            user.first_name = name_parts[0]

            if len(name_parts) > 1:
                user.last_name = name_parts[1]

            user.email = form.cleaned_data["email"]

            user.save()

            messages.success(
                request,
                "Registration successful. Please login."
            )

            return redirect("login")

    else:

        form = RegisterForm()

    return render(
        request,
        "banking/authentication/register.html",
        {"form": form}
    )


# =========================
# LOGIN
# =========================

def login_view(request):


    if request.method == "POST":

        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:

            login(request, user)

            return redirect("dashboard")

        messages.error(
            request,
            "Invalid username or password."
        )

    return render(
        request,
        "banking/authentication/login.html"
    )


# =========================
# LOGOUT
# =========================

def logout_view(request):

    logout(request)

    return redirect("login")



# =========================
# DASHBOARD
# =========================

@login_required
@login_required
def dashboard_view(request):

    accounts = BankAccount.objects.filter(
        user=request.user
    ).order_by("-opening_date")

    total_balance = sum(
        account.balance for account in accounts
    )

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

    account_count = accounts.filter(
        status="ACTIVE"
    ).count()

    recent_transactions = Transaction.objects.filter(
        account__user=request.user
    ).select_related(
        "account"
    ).order_by("-created_at")[:5]

    beneficiary_count = Beneficiary.objects.filter(
        user=request.user
    ).count()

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