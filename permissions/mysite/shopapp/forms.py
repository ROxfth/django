from django import forms
from django.contrib.auth.models import Group

from .models import Product, Order


class ProductForm(forms.ModelForm):
    """
    Форма для создания и редактирования объектов модели Product.

    Использует ModelForm для автоматической генерации полей
    на основе модели 'Product'.

    Attributes:
        Meta (Type[forms.ModelForm.Meta]): Внутренний класс, определяющий
            модель и поля формы.
    """
    class Meta:
        model = Product
        fields = 'name', 'price', 'description', 'discount'


class OrderForm(forms.ModelForm):
    """
    Форма для создания и обновления заказов (Order).

    Поля автоматически берутся из модели 'Order' для удобства
    создания формы заказа товаров.
    """
    class Meta:
        model = Order
        fields = 'delivery_address', 'promocode', 'user', 'products'


class GroupForm(forms.ModelForm):
    """
    Форма для создания и редактирования групп пользователей (Group).

    Используется встроенная модель 'django.contrib.auth.models.Group'.
    """
    class Meta:
        model = Group
        fields = 'name',
