from django import forms
from banking.models import BankAccount, Beneficiary


class BillPaymentForm(forms.Form):

    account = forms.ModelChoiceField(
        queryset=BankAccount.objects.none(),
        empty_label="Select Account"
    )

    bill_type = forms.ChoiceField(
        choices=[
            ("", "Select Bill Type"),
            ("ELECTRICITY", "Electricity"),
            ("WATER", "Water"),
            ("MOBILE", "Mobile"),
            ("DTH", "DTH"),
            ("INTERNET", "Internet"),
        ]
    )

    consumer_number = forms.CharField(
        max_length=50,
        widget=forms.TextInput(
            attrs={
                "placeholder": "Enter consumer number"
            }
        )
    )

    amount = forms.DecimalField(
        max_digits=15,
        decimal_places=2,
        min_value=1,
        widget=forms.NumberInput(
            attrs={
                "placeholder": "Enter amount"
            }
        )
    )

    remarks = forms.CharField(
        required=False,
        widget=forms.TextInput(
            attrs={
                "placeholder": "Enter remarks (optional)"
            }
        )
    )

    def __init__(self, user, *args, **kwargs):

        super().__init__(*args, **kwargs)

        self.fields["account"].queryset = BankAccount.objects.filter(
            user=user,
            status="ACTIVE"
        )

class FundTransferForm(forms.Form):

    from_account = forms.ModelChoiceField(
        queryset=BankAccount.objects.none(),
        empty_label="Select Account"
    )

    beneficiary = forms.ModelChoiceField(
        queryset=Beneficiary.objects.none(),
        empty_label="Select Beneficiary"
    )

    amount = forms.DecimalField(
        max_digits=15,
        decimal_places=2,
        min_value=1,
        widget=forms.NumberInput(
            attrs={
                "placeholder": "Enter amount"
            }
        )
    )

    remarks = forms.CharField(
        required=False,
        widget=forms.TextInput(
            attrs={
                "placeholder": "Enter remarks (optional)"
            }
        )
    )

    def __init__(self, user, *args, **kwargs):

        super().__init__(*args, **kwargs)

        self.fields["from_account"].queryset = BankAccount.objects.filter(
            user=user,
            status="ACTIVE"
        )

        self.fields["beneficiary"].queryset = Beneficiary.objects.filter(
            user=user,
            is_active=True
        )