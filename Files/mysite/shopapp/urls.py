from django.urls import path
from .views import (
    ShopIndexView,
    GroupsListView,
    ProductsDetailsView,
    ProductsListView,
    OrdersListView,
    OrdersDetailView,
    ProductsCreateView,
    ProductUpdateView,
    ProductDeleteView,
    OrderCreateView,
    OrderUpdateView,
    OrderDeleteView,
    ProductDataExportView,
    orders_export_view,
)

app_name: str = 'shopapp'

urlpatterns: list = [
    path('', ShopIndexView.as_view(), name='index'),  # .as_view - превращает класс в view-функцию
    path('groups/', GroupsListView.as_view(), name='groups_list'),
    path('products/', ProductsListView.as_view(), name='product_list'),
    path('products/export/', ProductDataExportView.as_view(), name='products-export'),
    path('products/create/', ProductsCreateView.as_view(), name='product_create'),
    path('products/<int:pk>/', ProductsDetailsView.as_view(), name='product_details'),
    path('products/<int:pk>/update/', ProductUpdateView.as_view(), name='product_update'),
    path('products/<int:pk>/archived/', ProductDeleteView.as_view(), name='product_delete'),
    path('orders/', OrdersListView.as_view(), name='order_list'),
    path('orders/export/', orders_export_view, name='orders-export'),
    path('orders/create/', OrderCreateView.as_view(), name='create_order'),
    path('orders/<int:pk>/', OrdersDetailView.as_view(), name='order_details'),
    path('orders/<int:pk>/update/', OrderUpdateView.as_view(), name='order_update'),
    path('orders/<int:pk>/delete/', OrderDeleteView.as_view(), name='order_delete'),
]
