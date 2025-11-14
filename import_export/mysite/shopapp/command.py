from csv import DictReader
from io import TextIOWrapper
from django.contrib.auth.models import User

from shopapp.models import Order, Product


def save_csv_products(file, encoding):
    csv_file = TextIOWrapper(
        file,
        encoding=encoding,
    )
    reader = DictReader(csv_file)
    products = [
        Product(**row)
        for row in reader
    ]
    Product.objects.bulk_create(products)
    return products


def save_csv_orders(file, encoding=None):
    """Импорт заказов из CSV."""
    reader = csv.DictReader(file.read().decode('utf-8').splitlines())
    for row in reader:
        user = User.objects.get(id=row['user_id'])
        order = Order.objects.create(
            delivery_address=row['delivery_address'],
            promocode=row.get('promocode', ''),
            user=user,
        )
        product_ids = [int(pid) for pid in row['product_ids'].split(',') if pid.strip()]
        products = Product.objects.filter(id__in=product_ids)
        order.products.add(*products)
