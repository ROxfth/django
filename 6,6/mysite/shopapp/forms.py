from django import forms


class ProductForm(forms.Form):
    """Клас заменяющий форму для ввода инфо о пользователе"""
    name = forms.CharField(max_length=100)
    price = forms.DecimalField(min_value=1, max_value=1000000, decimal_places=2)
    description = forms.CharField(label='Product Description', widget=forms.Textarea)
