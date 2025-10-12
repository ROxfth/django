from django.core.management import BaseCommand

from shopapp.models import Product, Order


class Command(BaseCommand):
    help = 'Обновляет заказы'

    def handle(self, *args, **options):
        order = Order.objects.first()
        if not order:
            self.stdout.write("Заказ не найден")
            return

        products = Product.objects.all()
        for product in products:
            order.products.add(product)  # order.product связь многие ко многим

        order.save()

        self.stdout.write(
            self.style.SUCCESS(
                f"Продукты {order.products.all()} добавленные к заказу {order}"
            )
        )
