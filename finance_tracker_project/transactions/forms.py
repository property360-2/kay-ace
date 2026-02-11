from django import forms
from .models import Transaction, Category

class TransactionForm(forms.ModelForm):
    class Meta:
        model = Transaction
        fields = ['category', 'amount', 'type', 'description', 'date']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date', 'class': 'block w-full px-4 py-2 border border-slate-200 rounded-lg text-sm'}),
            'amount': forms.NumberInput(attrs={'step': '0.01', 'class': 'block w-full px-4 py-2 border border-slate-200 rounded-lg text-sm', 'placeholder': '0.00'}),
            'type': forms.Select(attrs={'class': 'block w-full px-4 py-2 border border-slate-200 rounded-lg text-sm'}),
            'description': forms.Textarea(attrs={'rows': 2, 'class': 'block w-full px-4 py-2 border border-slate-200 rounded-lg text-sm', 'placeholder': 'Optional details...'}),
            'category': forms.Select(attrs={'class': 'block w-full px-4 py-2 border border-slate-200 rounded-lg text-sm'}),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        if user:
            self.fields['category'].queryset = Category.objects.filter(user=user)

class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ['name', 'type', 'icon']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'block w-full px-4 py-2 border border-slate-200 rounded-lg text-sm', 'placeholder': 'e.g. Shopping'}),
            'type': forms.Select(attrs={'class': 'block w-full px-4 py-2 border border-slate-200 rounded-lg text-sm'}),
            'icon': forms.TextInput(attrs={'class': 'block w-full px-4 py-2 border border-slate-200 rounded-lg text-sm', 'placeholder': 'Material icon name (e.g. shopping_cart)'}),
        }
