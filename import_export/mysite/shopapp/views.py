"""
В этом модуле лежат различные наборы представлений.

Разные View интернет-магазина: по товарам, заказам и т.д.
"""
import csv
import logging
from timeit import default_timer
from csv import DictWriter

from django.contrib.auth.decorators import user_passes_test
from django.contrib.auth.models import Group
from django.contrib.syndication.views import Feed
from django.http import HttpRequest, HttpResponse, HttpResponseRedirect, JsonResponse
from django.shortcuts import render, redirect, reverse
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin, UserPassesTestMixin
from django.utils.translation import gettext_lazy as _
from rest_framework.generics import ListAPIView
from rest_framework.viewsets import ModelViewSet
from rest_framework.decorators import action
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser
from rest_framework.filters import SearchFilter, OrderingFilter
from django_filters.rest_framework import DjangoFilterBackend
from drf_spectacular.utils import extend_schema, OpenApiResponse

from .command import save_csv_products
from .forms import ProductForm, OrderForm, GroupForm
from .models import Product, Order, ProductImage
from .serializers import ProductSerializer, OrderSerializer

NO_IMAGES_MESSAGE = _("No images uploaded yet")

logger = logging.getLogger(__name__)


class LatestProductsFeed(Feed):
    """RSS-фид последних 5 товаров."""
    title = 'Последние товары в магазине'
    description = 'Обновления о новых и изменённых товарах'
    link = reverse_lazy('shopapp:product_list')

    def items(self):
        return Product.objects.filter(archived=False).order_by('-created_at')[:5]

    def item_title(self, item: Product) -> str:
        return item.name

    def item_description(self, item: Product) -> str:
        return item.description[:200] if item.description else 'Нет описания'

    def item_link(self, item: Product) -> str:
        return item.get_absolute_url()


@extend_schema(description='Product views CRUD')
class ProductViewSet(ModelViewSet):
    """API endpoint для управления продуктами магазина."""
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    filter_backends = [
        SearchFilter,  # фильтр по совпадению
        DjangoFilterBackend,  # фильтр по полям
        OrderingFilter,  # сортировка
    ]
    search_fields: list[str] = ['name', 'description']
    filterset_fields: list[str] = [
        'name',
        'description',
        'price',
        'discount',
        'archived',
    ]  # стандартный фильтр, по которому модно делать фильтрацию
    ordering_fields: list[str] = [
        'name',
        'price',
        'discount',
    ]  # сортировка по этим полям

    def perform_create(self, serializer):
        """Автоматически проставляет текущего пользователя в поле created_by."""
        serializer.save(created_by=self.request.user)

    @extend_schema(
        summary='Get one product by ID',
        description='Retrieve **product**, return 404 if not found',
        responses={
            200: ProductSerializer,
            404: OpenApiResponse(description='Empty response, product by id not found'),
        },
    )
    def retrieve(self, *args, **kwargs):
        return super().retrieve(*args, **kwargs)

    @action(methods=['get'], detail=False)
    def download_csv(self, request: Request):
        response = HttpResponse(content_type='text/csv')
        filename = 'products-export.csv'
        response['Content-Disposition'] = f'attachment; filename={filename}'
        queryset = self.filter_queryset(self.get_queryset())
        fields = [
            'name',
            'description',
            'price',
            'discount',
        ]
        queryset = queryset.only(*fields)
        writer = DictWriter(response, fieldnames=fields)
        writer.writeheader()

        for product in queryset:
            writer.writerow({
                field: getattr(product, field)
                for field in fields
            })

        return response

    @action(
        methods=['post'],
        detail=False,
        parser_classes=[MultiPartParser],
    )
    def upload_csv(self, request: Request):
        products = save_csv_products(
            request.FILES['file'].file,
            encoding=request.encoding,
        )
        serializer = self.get_serializer(products, many=True)
        return Response(serializer.data)


class OrderViewSet(ModelViewSet):
    """API endpoint для управления заказами."""
    queryset = Order.objects.all()
    serializer_class = OrderSerializer
    filter_backends = [
        SearchFilter,
        DjangoFilterBackend,
        OrderingFilter,
    ]
    search_fields: list[str] = ['delivery_address', 'promocode', 'user__username']
    filterset_fields: list[str] = [
        'delivery_address',
        'promocode',
        'created_at',
        'user',
        'products',
    ]
    ordering_fields: list[str] = ['created_at', 'user__username']


class ShopIndexView(View):
    """Главная страница магазина со списком продуктов."""
    def get(self, request: HttpRequest) -> HttpResponse:
        """
        Обработка GET-запросов для главной страницы магазина.

        Args:
            request (HttpRequest): HTTP-запрос от клиента.

        Returns:
            HttpResponse: HTML-страница с данными о продуктах.
        """
        products: list = [
            ('laptop', 1999),
            ('desktop', 2999),
            ('smartphone', 999),
        ]
        context: dict = {
            "time_running": default_timer(),
            "products": products,
            "items": 3,
        }
        logger.debug('Products for shop index: %s', products)
        logger.info('Rendering shop index')
        return render(request, 'shopapp/shop-index.html', context=context)


class GroupsListView(View):
    """Представление для отображения и создания групп пользователей."""
    def get(self, request: HttpRequest) -> HttpResponse:
        """
        Обработка GET-запросов и отображение всех существующих групп.

        Args:
            request (HttpRequest): HTTP-запрос от клиента.

        Returns:
            HttpResponse: HTML-страница со списком групп и формой добавления новой.
        """
        context: dict = {
            "form": GroupForm(),
            "groups": Group.objects.prefetch_related('permissions').all(),
        }  # вытаскивает все существующие группы и показывает в шаблоне
        return render(request, 'shopapp/group-list.html', context=context)

    def post(self, request: HttpRequest) -> HttpResponse:
        """
        Обработка POST-запросов и создание новой группы, если форма валидна.

        Args:
            request (HttpRequest): HTTP-запрос от клиента.

        Returns:
            HttpResponse: Перенаправление обратно на текущую страницу.
        """
        form = GroupForm(request.POST)
        if form.is_valid():
            form.save()
        return redirect(request.path)


class ProductsDetailsView(DetailView):
    """Детальная информация о конкретном продукте."""
    template_name = 'shopapp/product_details.html'
    queryset = Product.objects.prefetch_related('images')
    context_object_name = 'product'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['images_count'] = self.object.images.count()
        context['no_images_message'] = _("No images uploaded yet")
        return context


class ProductsListView(ListView):
    """Информация о всех продуктах."""
    template_name = 'shopapp/product_list.html'
    # model = Product
    context_object_name = 'products'
    queryset = Product.objects.filter(archived=False)  # убирает из списка заархивированные продукты


class ProductsCreateView(PermissionRequiredMixin, CreateView):
    """Создание нового продукта через форму."""
    template_name = 'shopapp/product_form.html'
    permission_required = 'shopapp.add_product'
    model = Product
    form_class = ProductForm  # создание полей через форму ProductForm
    success_url = reverse_lazy("shopapp:product_list")

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        return super().form_valid(form)


class ProductUpdateView(UserPassesTestMixin, UpdateView):
    """Редактирование информации о продукте."""
    model = Product
    form_class = ProductForm
    template_name_suffix = '_update_form'

    def test_func(self):
        obj = self.get_object()
        return self.request.user.is_superuser or (
                self.request.user.has_perm('shopapp.change_product') and
                obj.created_by == self.request.user
        )

    def get_success_url(self) -> str:
        """
        Возврат URL для перенаправления после успешного обновления продукта.

        Returns:
            str: URL детальной страницы обновленного продукта.
        """
        return reverse(
            "shopapp:product_details",
            kwargs={"pk": self.object.pk}
        )

    def form_valid(self, form):
        response = super().form_valid(form)
        for image in form.files.getlist('images'):
            ProductImage.objects.create(
                product=self.object,
                image=image,
            )

        return response


class ProductDeleteView(DeleteView):
    """Архивирование (мягкое удаление) продукта."""
    model = Product
    success_url = reverse_lazy("shopapp:product_list")
    template_name = 'shopapp/product_confirm_delete.html'

    def form_valid(self, form) -> HttpResponseRedirect:
        """
        Пометка продукта как архивированный вместо удаления.

        Args:
            form (Form): Подтверждающая форма удаления.

        Returns:
            HttpResponseRedirect: Перенаправление на страницу списка продуктов.
        """
        susses_url = self.get_success_url()
        self.object.archived = True  # продукт будет архивироваться, а не удаляться
        self.object.save()
        return HttpResponseRedirect(susses_url)


class ProductDataExportView(View):
    def get(self, request: HttpRequest) -> JsonResponse:
        products = Product.objects.order_by('pk').all()
        products_data = [
            {
                'pk': product.pk,
                'name': product.name,
                'price': product.price,
                'archived': product.archived,
            }
            for product in products
        ]
        elem = products_data[0]
        name = elem['nyme']
        print('name', name)
        return JsonResponse({'products': products_data})


class OrdersListView(LoginRequiredMixin, ListView):  # LoginRequiredMixin дает допуск к просмотру заказов только зарег пользов.
    """Представление списка всех заказов."""
    template_name = 'shopapp/order_list.html'
    queryset = (
        Order.objects
        .select_related('user')
        .prefetch_related('products')
    )


class OrdersDetailView(PermissionRequiredMixin, DetailView):
    """Подробная информация о заказе."""
    permission_required = 'shopapp.view_order'
    template_name = 'shopapp/order_detail.html'
    queryset = (
        Order.objects
        .select_related('user')
        .prefetch_related('products')
    )
    context_object_name = 'object'


class OrdersExportView(View):
    def get(self, request: HttpRequest) -> JsonResponse:
        orders = Order.objects.select_related('user').prefetch_related('products').all()
        orders_data = [
            {
                'id': order.pk,
                'delivery_address': order.delivery_address,
                'promocode': order.promocode,
                'user_id': order.user.pk,
                'products': [product.pk for product in order.products.all()],
            }
            for order in orders
        ]
        return JsonResponse({'orders': orders_data})


class OrderCreateView(CreateView):
    """Создание нового заказа на товары."""
    template_name = 'shopapp/create_order.html'
    model = Order
    form_class = OrderForm
    success_url = reverse_lazy("shopapp:order_list")


class OrderUpdateView(UpdateView):
    """Редактирование существующего заказа."""
    template_name_suffix = '_update_form'  # Использует order_update_form.html
    model = Order
    form_class = OrderForm

    def get_success_url(self) -> str:
        """
        Возврат URL страницы заказа после обновления.

        Returns:
            str: URL заказа.
        """
        return reverse("shopapp:order_details", kwargs={"pk": self.object.pk})


class OrderDeleteView(DeleteView):
    """Удаление заказа."""
    template_name = 'shopapp/order_confirm_delete.html'
    model = Order
    success_url = reverse_lazy("shopapp:order_list")


orders_export_view = user_passes_test(lambda u: u.is_staff)(OrdersExportView.as_view())
