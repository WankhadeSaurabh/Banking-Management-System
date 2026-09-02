from django.contrib import admin

# Register your models here.
from django.contrib import admin

from .models import BankAccount, Beneficiary


@admin.register(BankAccount)
class BankAccountAdmin(admin.ModelAdmin):

    list_display = (
        "account_number",
        "user",
        "account_type",
        "balance",
        "status",
        "opening_date",
    )

    list_filter = (
        "status",
        "account_type",
    )

    search_fields = (
        "account_number",
        "user__username",
        "user__email",
    )


@admin.register(Beneficiary)
class BeneficiaryAdmin(admin.ModelAdmin):

    list_display = (
        "name",
        "user",
        "account_number",
        "ifsc_code",
        "bank_name",
        "is_active",
    )

    list_filter = (
        "is_active",
    )

    search_fields = (
        "name",
        "account_number",
        "user__username",
    )