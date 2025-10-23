from timeit import default_timer

from django.contrib.auth.models import Group
from django.http import HttpRequest, HttpResponse, HttpResponseRedirect
from django.shortcuts import render, redirect, reverse
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView

from .forms import ProductForm, OrderForm, GroupForm
from .models import Product, Order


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
        }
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
    model = Product
    context_object_name = 'product'


class ProductsListView(ListView):
    """Информация о всех продуктах."""
    template_name = 'shopapp/product_list.html'
    # model = Product
    context_object_name = 'products'
    queryset = Product.objects.filter(archived=False)  # убирает из списка заархивированные продукты


class ProductsCreateView(CreateView):
    """Создание нового продукта через форму."""
    template_name = 'shopapp/product_form.html'
    model = Product
    # fields = 'name', 'price', 'description', 'discount'
    form_class = ProductForm  # создание полей через форму ProductForm
    success_url = reverse_lazy("shopapp:product_list")


class ProductUpdateView(UpdateView):
    """Редактирование информации о продукте."""
    model = Product
    # fields = 'name', 'price', 'description', 'discount'
    form_class = ProductForm
    template_name_suffix = '_update_form'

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


class OrdersListView(ListView):
    """Представление списка всех заказов."""
    template_name = 'shopapp/order_list.html'
    queryset = (
        Order.objects
        .select_related('user')
        .prefetch_related('products')
    )


class OrdersDetailView(DetailView):
    """Подробная информация о заказе."""
    template_name = 'shopapp/order_detail.html'
    queryset = (
        Order.objects
        .select_related('user')
        .prefetch_related('products')
    )
    context_object_name = 'object'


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
