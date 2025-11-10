from django.contrib.auth import get_user_model
from django.core.management import BaseCommand

from shopapp.models import Product


class Command(BaseCommand):
    def handle(self, *args, **options):
        self.stdout.write("Start demo bulk actions")

        # result = Product.objects.filter(
        #     name__contains="Smartphone"
        # ).update(discount=10)  # групповое обновление

        User = get_user_model()
        user = User.objects.first()

        info = [
            ('Smartphone 1', 199),
            ('Smartphone 2', 299),
            ('Smartphone 3', 999),
        ]

        products = [
            Product(name=name, price=price, created_by=user)
            for name, price in info
        ]

        result = Product.objects.bulk_create(products)  # bulk_create - множественная вставка в бд

        for obj in result:
            print(obj)

        self.stdout.write('Done')
