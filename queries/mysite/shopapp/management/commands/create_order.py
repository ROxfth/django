from django.contrib.auth.models import User
from django.core.management import BaseCommand
from django.db import transaction

from shopapp.models import Order, Product


class Command(BaseCommand):
    @transaction.atomic  # атомарная транзакция(или все, или ничего)
    def handle(self, *args, **options):
        self.stdout.write("Создание заказа с товарами")
        user = User.objects.get(username="admin")
        # products = Product.objects.defer("description", "price", "created_at").all()  # defer-поля, кот не нужны
        products = Product.objects.only("id", "name").all()  # only-поля, кот нужны
        order, created = Order.objects.get_or_create(
            delivery_address="ул. Пупкина-153",
            promocode="333",
            user=user,
        )
        for product in products:
            order.products.add(product)
        order.save()
        self.stdout.write(f'Заказ создан {order}')
