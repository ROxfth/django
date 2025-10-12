from django import forms

from .models import Product, Order


class ProductForm(forms.ModelForm):
    """Клас заменяющий форму для ввода инфо о продукте через ModelForm, автоматически генерирует форму"""
    class Meta:
        model = Product
        fields = 'name', 'price', 'description', 'discount'


class OrderForm(forms.ModelForm):
    """Форма для создания заказа на основе ModelForm"""
    class Meta:
        model = Order
        fields = 'delivery_address', 'promocode', 'user', 'products'
