from random import choices
from string import ascii_letters

from django.conf import settings
from django.contrib.auth.models import User, Permission
from django.test import TestCase
from django.urls import reverse

from shopapp.models import Product, Order
from shopapp.utils import add_two_num


class AddTwoNumTestCase(TestCase):
    """Тест для функции add_two_num."""
    def test_add_two_num(self):
        """Проверяет, что функция корректно складывает два числа."""
        result = add_two_num(2, 3)
        self.assertEqual(result, 5)


class ProductCreateViewTestCase(TestCase):
    """Тест для представления создания продукта."""
    @classmethod
    def setUpClass(cls):
        """Создаёт тестового пользователя и выдаёт ему разрешение на добавление продукта."""
        cls.user = User.objects.create_user(
            username='testuser',
            password='Test123456',
            is_staff=True
        )
        permission = Permission.objects.get(
            codename='add_product',
            content_type__app_label='shopapp'
        )
        cls.user.user_permissions.add(permission)

    @classmethod
    def tearDownClass(cls):
        """Удаляет тестового пользователя после всех тестов."""
        cls.user.delete()

    def setUp(self):
        """Авторизует пользователя и подготавливает данные для теста."""
        self.client.force_login(self.user)
        self.product_name = ''.join(choices(ascii_letters, k=10))
        Product.objects.filter(name=self.product_name).delete()

    def test_create_product(self):
        """Проверяет, что администратор может успешно создать продукт."""
        self.assertTrue(self.client.session.get('_auth_user_id'), "User is not authenticated")
        response = self.client.post(
            reverse('shopapp:product_create'),
            {
                'name': self.product_name,
                'price': '123.12',
                'description': 'super puper table',
                'discount': '5',
            }
        )
        self.assertRedirects(response, reverse('shopapp:product_list'))
        self.assertTrue(
            Product.objects.filter(name=self.product_name).exists()
        )


class ProductDetailViewTestCase(TestCase):
    """Тест для детального представления продукта."""
    @classmethod
    def setUpClass(cls):  # выполняется перед каждым тестом
        """Создаёт тестового пользователя и продукт."""
        cls.user = User.objects.create_user(username='tester', password='12345', is_staff=True)  # создаём тестового пользователя
        cls.product = Product.objects.create(
            name='Best product',
            created_by=cls.user
        )  # создаём продукт

    @classmethod
    def tearDownClass(cls):  # выполняется после каждого теста
        """Удаляет созданные объекты после выполнения тестов."""
        cls.product.delete()
        cls.user.delete()

    def test_get_product(self):
        """Проверяет, что страница продукта возвращает статус 200."""
        response = self.client.get(
            reverse('shopapp:product_details', kwargs={'pk': self.product.pk})
        )
        self.assertEqual(response.status_code, 200)

    def test_get_product_and_check_content(self):
        """Проверяет, что страница продукта содержит его имя."""
        response = self.client.get(
            reverse('shopapp:product_details', kwargs={'pk': self.product.pk})
        )
        self.assertContains(response, self.product.name)


class ProductListViewTestCase(TestCase):
    """Тест для списка продуктов."""
    fixtures = [
        'products-fixture.json',
    ]

    @classmethod
    def setUpClass(cls):
        """Создаёт тестового пользователя."""
        cls.user = User.objects.create_user(
            id=1,
            username='testuser',
            password='Test123456',
        )

    @classmethod
    def tearDownClass(cls):
        """Удаляет тестового пользователя."""
        cls.user.delete()

    def test_products(self):
        """Проверяет, что список продуктов корректно загружается и использует нужный шаблон."""
        response = self.client.get(reverse('shopapp:product_list'))
        self.assertQuerySetEqual(
            qs=Product.objects.filter(archived=False).all(),  # ожидаемые данные
            values=(p.pk for p in response.context['products']),  # данные полученные сейчас
            transform=lambda p: p.pk,  # преобразование данных из QuerySet, для сравнения с values
        )
        self.assertTemplateUsed(response, 'shopapp/product_list.html')


class OrdersListViewTestCase(TestCase):
    """Тест для списка заказов."""
    @classmethod
    def setUpClass(cls):
        """Создаёт тестового пользователя."""
        cls.user = User.objects.create_user(username='testuser', password='Test123456')

    @classmethod
    def tearDownClass(cls):
        """Удаляет тестового пользователя."""
        cls.user.delete()

    def setUp(self):
        """Авторизует пользователя."""
        self.client.force_login(self.user)  # принудительно вставляем пользователя из setUpClass

    def test_orders_view(self):
        """Проверяет, что страница заказов содержит заголовок 'Orders:'."""
        response = self.client.get(reverse('shopapp:order_list'))
        self.assertContains(response, 'Orders:')

    def test_orders_view_not_authenticated(self):
        """Проверяет, что неавторизованный пользователь перенаправляется на логин."""
        self.client.logout()
        response = self.client.get(reverse('shopapp:order_list'))
        self.assertEqual(response.status_code, 302)
        self.assertIn(str(settings.LOGIN_URL), response.url)


class ProductsExportViewTestCase(TestCase):
    """Тесты для экспорта продуктов в JSON."""
    fixtures = [
        'products-fixture.json'
    ]

    @classmethod
    def setUpClass(cls):
        """Создаёт тестового пользователя."""
        cls.user = User.objects.create_user(id=1, username='testuser', password='Test123456')

    @classmethod
    def tearDownClass(cls):
        """Удаляет тестового пользователя."""
        cls.user.delete()

    def test_get_products_view(self):
        """Проверяет корректность данных при экспорте продуктов.(Тест по TDD)"""
        response = self.client.get(
            reverse('shopapp:products-export')
        )
        self.assertEqual(response.status_code, 200)
        products = Product.objects.order_by('pk').all()
        expected_data = [
            {
                'pk': product.pk,
                'name': product.name,
                'price': str(product.price),
                'archived': product.archived,
            }
            for product in products
        ]
        products_data = response.json()
        self.assertEqual(
            products_data['products'],
            expected_data,
        )


class OrderDetailViewTestCase(TestCase):
    """Тесты для детальной страницы заказа."""
    @classmethod
    def setUpClass(cls):
        """Создаёт пользователя с правом просмотра заказов."""
        cls.user = User.objects.create_user(
            username='testuser',
            password='Test123456',
            is_staff=True,
        )
        permission = Permission.objects.get(codename='view_order', content_type__app_label='shopapp')
        cls.user.user_permissions.add(permission)

    @classmethod
    def tearDownClass(cls):
        """Удаляет тестового пользователя."""
        cls.user.delete()

    def setUp(self):
        """Авторизует пользователя и создаёт тестовый заказ и продукт."""
        self.client.login(username='testuser', password='Test123456')
        # Создать тестовый продукт
        self.product = Product.objects.create(
            name='Test Product',
            price=100.00,
            created_by=self.user
        )
        # Создать тестовый заказ
        self.order = Order.objects.create(
            delivery_address='Test Address',
            promocode='TESTPROMO',
            user=self.user
        )
        self.order.products.add(self.product)

    def tearDown(self):
        """Удаляет тестовые объекты."""
        self.order.delete()
        self.product.delete()

    def test_order_details(self):
        """Проверяет, что страница заказа возвращает корректные данные."""
        response = self.client.get(reverse('shopapp:order_details', kwargs={'pk': self.order.pk}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.order.delivery_address)
        self.assertContains(response, self.order.promocode)
        self.assertEqual(response.context['object'].pk, self.order.pk)
        self.assertTemplateUsed(response, 'shopapp/order_detail.html')


class OrdersExportTestCase(TestCase):
    """Тесты для экспорта заказов в JSON."""
    fixtures = [
        'users-fixture.json',
        'products-fixture.json',
        'orders-fixture.json',
    ]

    @classmethod
    def setUpClass(cls):
        """Создаёт админина для тестов."""
        cls.user = User.objects.create_user(username='staffuser', password='Test123456', is_staff=True)

    @classmethod
    def tearDownClass(cls):
        """Удаляет админина после тестов."""
        cls.user.delete()

    def setUp(self):
        """Авторизует админина перед тестом."""
        self.client.login(username='staffuser', password='Test123456')

    def test_get_orders_view(self):
        """Проверяет корректность экспорта заказов."""
        response = self.client.get(reverse('shopapp:orders-export'))
        self.assertEqual(response.status_code, 200)
        orders = Order.objects.select_related('user').prefetch_related('products').all()
        expected_data = [
            {
                'id': order.pk,
                'delivery_address': order.delivery_address,
                'promocode': order.promocode,
                'user_id': order.user.pk,
                'products': [product.pk for product in order.products.all()],
            }
            for order in orders
        ]
        orders_data = response.json()
        self.assertEqual(orders_data['orders'], expected_data)
