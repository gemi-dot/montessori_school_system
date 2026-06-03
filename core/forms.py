from django import forms

from .models import ExpenseTransaction, Payment, RecurringExpenseProfile


class PaymentEntryForm(forms.ModelForm):
    class Meta:
        model = Payment
        fields = ["amount", "payment_date", "method", "reference", "received_by", "notes"]
        widgets = {
            "amount": forms.NumberInput(attrs={"class": "form-control", "step": "0.01", "min": "0.01"}),
            "payment_date": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
            "method": forms.Select(attrs={"class": "form-select"}),
            "reference": forms.TextInput(attrs={"class": "form-control", "placeholder": "Reference number (optional)"}),
            "received_by": forms.TextInput(attrs={"class": "form-control", "placeholder": "Cashier or staff name"}),
            "notes": forms.Textarea(attrs={"class": "form-control", "rows": 3, "placeholder": "Notes (optional)"}),
        }


class ExpenseTransactionForm(forms.ModelForm):
    class Meta:
        model = ExpenseTransaction
        fields = [
            "school_year",
            "category",
            "expense_date",
            "description",
            "amount",
            "expense_type",
            "method",
            "reference",
            "vendor",
            "paid_by",
            "notes",
        ]
        widgets = {
            "school_year": forms.Select(attrs={"class": "form-select"}),
            "category": forms.Select(attrs={"class": "form-select"}),
            "expense_date": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
            "description": forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g., Cement and steel for classroom extension"}),
            "amount": forms.NumberInput(attrs={"class": "form-control", "step": "0.01", "min": "0.01"}),
            "expense_type": forms.Select(attrs={"class": "form-select"}),
            "method": forms.Select(attrs={"class": "form-select"}),
            "reference": forms.TextInput(attrs={"class": "form-control", "placeholder": "Receipt or transaction reference (optional)"}),
            "vendor": forms.TextInput(attrs={"class": "form-control", "placeholder": "Vendor or payee (optional)"}),
            "paid_by": forms.TextInput(attrs={"class": "form-control", "placeholder": "Person who paid (optional)"}),
            "notes": forms.Textarea(attrs={"class": "form-control", "rows": 3, "placeholder": "Additional notes (optional)"}),
        }


class RecurringExpenseProfileForm(forms.ModelForm):
    class Meta:
        model = RecurringExpenseProfile
        fields = [
            "school_year",
            "category",
            "description",
            "amount",
            "expense_type",
            "method",
            "vendor",
            "paid_by",
            "day_of_month",
            "start_date",
            "end_date",
            "is_active",
            "notes",
        ]
        widgets = {
            "school_year": forms.Select(attrs={"class": "form-select"}),
            "category": forms.Select(attrs={"class": "form-select"}),
            "description": forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g., Monthly teacher salaries"}),
            "amount": forms.NumberInput(attrs={"class": "form-control", "step": "0.01", "min": "0.01"}),
            "expense_type": forms.Select(attrs={"class": "form-select"}),
            "method": forms.Select(attrs={"class": "form-select"}),
            "vendor": forms.TextInput(attrs={"class": "form-control", "placeholder": "Vendor or payee (optional)"}),
            "paid_by": forms.TextInput(attrs={"class": "form-control", "placeholder": "Paid by (optional)"}),
            "day_of_month": forms.NumberInput(attrs={"class": "form-control", "min": "1", "max": "31"}),
            "start_date": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
            "end_date": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
            "is_active": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "notes": forms.Textarea(attrs={"class": "form-control", "rows": 3, "placeholder": "Notes (optional)"}),
        }
