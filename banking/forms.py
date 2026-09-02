from django import forms
from django.contrib.auth.models import User
from .models import BankAccount , Beneficiary 
from accounts.models import CustomerProfile
from .models import NotificationSettings, SecuritySettings

class CreateAccountForm(forms.ModelForm):

    class Meta:
        model = BankAccount

        fields = [
            "account_type",
            "balance",
            "ifsc_code",
            "branch_name",
        ]

        widgets = {
            "account_type": forms.Select(
                attrs={
                    "class": "form-control",
                }
            ),

            "balance": forms.NumberInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Enter initial deposit",
                    "min": "0",
                    "step": "0.01",
                }
            ),

            "ifsc_code": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Enter IFSC code",
                    "maxlength": "11",
                }
            ),

            "branch_name": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Enter branch name",
                }
            ),
        }

        labels = {
            "account_type": "Account Type",
            "balance": "Initial Deposit",
            "ifsc_code": "IFSC Code",
            "branch_name": "Branch Name",
        }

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
        ).order_by("-created_at")

class ProfileForm(forms.ModelForm):

    first_name = forms.CharField(
        max_length=150,
        required=True,
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "Enter first name",
            }
        )
    )

    last_name = forms.CharField(
        max_length=150,
        required=True,
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "Enter last name",
            }
        )
    )

    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(
            attrs={
                "class": "form-control",
                "placeholder": "Enter email",
            }
        )
    )

    class Meta:

        model = CustomerProfile

        fields = [
            "mobile",
            "address",
            "date_of_birth",
            "profile_image",
        ]

        widgets = {

            "mobile": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Enter mobile number",
                }
            ),

            "address": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "placeholder": "Enter address",
                    "rows": 3,
                }
            ),

            "date_of_birth": forms.DateInput(
                attrs={
                    "class": "form-control",
                    "type": "date",
                }
            ),

            "profile_image": forms.FileInput(
                attrs={
                    "class": "form-control",
                }
            ),
        }

    def __init__(self, user, *args, **kwargs):

        super().__init__(*args, **kwargs)

        self.user = user

        # Existing User information
        self.fields["first_name"].initial = user.first_name
        self.fields["last_name"].initial = user.last_name
        self.fields["email"].initial = user.email

    def save(self, commit=True):

        profile = super().save(commit=False)

        # Update Django User
        self.user.first_name = self.cleaned_data["first_name"]
        self.user.last_name = self.cleaned_data["last_name"]
        self.user.email = self.cleaned_data["email"]

        if commit:

            self.user.save()

            profile.user = self.user
            profile.save()

        return profile

class NotificationSettingsForm(forms.ModelForm):

    class Meta:
        model = NotificationSettings

        fields = [
            "transaction_notifications",
            "email_notifications",
            "security_notifications",
        ]
class SecuritySettingsForm(forms.ModelForm):

    class Meta:
        model = SecuritySettings

        fields = [
            "login_alerts",
            "card_security_alerts",
            "transaction_alerts",
        ]

        widgets = {
            "login_alerts": forms.CheckboxInput(
                attrs={
                    "class": "security-checkbox"
                }
            ),

            "card_security_alerts": forms.CheckboxInput(
                attrs={
                    "class": "security-checkbox"
                }
            ),

            "transaction_alerts": forms.CheckboxInput(
                attrs={
                    "class": "security-checkbox"
                }
            ),
        }