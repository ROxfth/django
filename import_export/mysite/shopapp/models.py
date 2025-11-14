from django.contrib.auth.models import User
from django.db import models
from django.urls import reverse
from django.utils.translation import gettext_lazy as _


def product_preview_directory_path(instance: 'Product', filename: str) -> str:
    return f'products/product_{instance.pk}/preview/{filename}'


class Product(models.Model):
    """
    Модель товара магазина.

    Заказы тут: :model:`shopapp.Order`
    """
    class Meta:
        """Метаданные модели Product."""
        ordering = ['name', 'price']
        verbose_name = _('Product')
        verbose_name_plural = _("Products")

    name = models.CharField(max_length=100, db_index=True)
    description = models.TextField(null=True, blank=True, db_index=True)
    price = models.DecimalField(default=0, max_digits=8, decimal_places=2)
    discount = models.SmallIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    archived = models.BooleanField(default=False)
    created_by = models.ForeignKey(User, on_delete=models.PROTECT, related_name='products', null=True, blank=True)
    preview = models.ImageField(null=True, blank=True, upload_to=product_preview_directory_path)

    def __str__(self) -> str:
        """
        Возврат строковых данных товара.

        Returns:
            str: Строка с идентификатором и названием товара.
        """
        return f'Product(pk={self.pk}, name={self.name!r})'

    def get_absolute_url(self):
        return reverse('shopapp:product_details', kwargs={'pk': self.pk})


def product_images_directory_path(instance: 'ProductImage', filename: str) -> str:
    return f'products/product_{instance.product.pk}/preview/{filename}'


class ProductImage(models.Model):
    """"""
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to=product_images_directory_path)
    description = models.CharField(max_length=200, null=False, blank=True)


class Order(models.Model):
    """Модель заказа в магазине."""
    delivery_address = models.TextField(null=True, blank=True)
    promocode = models.CharField(max_length=20, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    user = models.ForeignKey(User, on_delete=models.PROTECT)
    products = models.ManyToManyField(Product, related_name='orders')
    receipt = models.FileField(null=True, upload_to='orders/receipts/')  # поле для загрузки файла, сохр в orders/receipts/

    class Meta:
        verbose_name = _("Order")
        verbose_name_plural = _("Orders")

    def __str__(self) -> str:
        """
        Возврат строковых данных заказа.

        Returns:
            str: Строка с идентификатором и пользователем.
        """
        return f'Order(pk={self.pk}, user={self.user!r})'
