from django import forms
from products.models import Order


class OrderCreateForm(forms.ModelForm):
    discount_code = forms.CharField(
        required=False,
        label='Промокод',
        widget=forms.TextInput(attrs={
            'placeholder': 'Введите промокод'
        })
    )

    class Meta:
        model = Order
        fields = ['first_name', 'last_name', 'email', 'phone', 'address', 'notes']

