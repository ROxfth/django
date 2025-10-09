from django.contrib.auth.models import User
from django.db import models


class Product(models.Model):
    class Meta:  # клас Meta определяется внутри модели
        ordering = ['name', 'price']  # список полей, по кот осущ сортировка. 'name' - по возрастанию, '-name' -
        # по убыванию. через связь МкМ сортировка применится ко всем сущностям

        # db_table = 'tech_product'  # применение сортировки к таблице 'tech_product'
        # verbose_name_plural = 'products'  # применение множественного числа

    name = models.CharField(max_length=100)  # CharField - небольшой текст с ограниченным кол-вом символов. 100-символов
    description = models.TextField(null=True, blank=True)  # TextField - большой текст,
    # null=True - может быть пустым, blank=True - может быть пустой строкой
    price = models.DecimalField(default=0, max_digits=8, decimal_places=2)  # DecimalField - поле в котором используются
    # денежные выражения, max_digits - кол-во символов, decimal_places - кол-во знаков после запятой, которые займут из
    # max_digits(8, 2.  = 000000,00)
    discount = models.SmallIntegerField(default=0)  # SmallIntegerField - маленькое число
    created_at = models.DateTimeField(auto_now_add=True)  # DateTimeField - время, auto_now_add - время сейчас,
    # создастся автоматически
    archived = models.BooleanField(default=False)

    # # используется в административной панели и в коде
    # @property
    # def description_short(self) -> str:  # сокращает длину текста в описании продукта
    #     if not self.description:  # Проверяем, что description не None и не пустая строка
    #         return ""
    #     if len(self.description) < 48:
    #         return self.description
    #     return self.description[:48] + '...'  # сокращает длину текста до 48 символов + ...

    def __str__(self) -> str:
        return f'Product(pk={self.pk}, name={self.name!r})'  # возврат инфо о продукте в репрезентативном виде(!r)


class Order(models.Model):
    delivery_address = models.TextField(null=True, blank=True)
    promocode = models.CharField(max_length=20, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    user = models.ForeignKey(User, on_delete=models.PROTECT)  # вторичный ключ, при удалении User, заказ не удалится,
    # связь 1 к 1
    products = models.ManyToManyField(Product, related_name='orders')  # related_name - как с Product получать
    # список заказов
