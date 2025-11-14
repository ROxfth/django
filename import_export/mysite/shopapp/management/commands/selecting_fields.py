from django.contrib.auth.models import User
from django.core.management import BaseCommand

from shopapp.models import Product


class Command(BaseCommand):
    def handle(self, *args, **options):
        self.stdout.write("Start demo selected fields")

        users_info = User.objects.values_list("username", flat=True)
        print(111, users_info)
        for user_info in users_info:
            print(222, user_info)

        products_values = Product.objects.values("pk", "name")  # выгрузка из бд нужных полей
        for p_values in products_values:
            print(p_values)

        self.stdout.write('Done')
