from django.contrib import admin
from django.db.models import QuerySet, ImageField
from django.http import HttpRequest

from .forms import MultipleFileInput
from .models import Product, Order, ProductImage
from .admin_mixins import ExportAsCSVMixin


# отображение в продуктах, к какому заказу он относится
class OrderInline(admin.TabularInline):
    model = Product.orders.through


class ProductInline(admin.StackedInline):
    model = ProductImage
    extra = 1  # Количество пустых форм для добавления новых изображений
    fields = ('image', 'description')  # Поля для отображения
    formfield_overrides = {
        ImageField: {'widget': MultipleFileInput},  # Используем кастомный виджет
    }


# архивация продуктов
@admin.action(description='Archive products')
def merc_archived(modeladmin: admin.ModelAdmin, request: HttpRequest, queryset: QuerySet):
    queryset.update(archived=True)


# разархивация продуктов
@admin.action(description='Unarchived products')
def merc_unarchived(modeladmin: admin.ModelAdmin, request: HttpRequest, queryset: QuerySet):
    queryset.update(archived=False)


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin, ExportAsCSVMixin):
    actions = [
        merc_archived,  # добавляет к полю actions архивацию
        merc_unarchived,  # добавляет к полю actions раэархивацию
        'export_csv',
    ]
    inlines = [
        OrderInline,
        ProductInline,
    ]
    list_display = 'pk', 'name', 'description_short', 'price', 'discount', 'archived'  # отображение описания в административной панели
    list_display_links = 'pk', 'name'  # чтобы имя стало активной ссылкой
    ordering = ('name', '-pk')  # сортировка name - по возрастанию, pk - по убыванию
    search_fields = ('name', 'description', 'price')  # поиск по полям
    fieldsets = [
        (None, {
            'fields': ('name', 'description')
        }),
        ('Price options', {  # добавляет вкладку скрыть-раскрыть
            'fields': ('price', 'discount'),
            'classes': ('collapse', 'wide'),  # 'collapse - дает возможность скрыть поле, 'wide' - сдвигает данные к центру
        }),
        ('Extra options', {
            'fields': ('archived',),
            'classes': ('collapse',),
            'description': 'Filed "archived" is for soft delete',  # описание под полем
        }),
        ('Images', {
            'fields': ('preview',),
        }),
    ]  # группировка по полям

    # используется только в административной панели
    def description_short(self, obj: Product) -> str:  # сокращает длину текста в описании продукта
        if not obj.description:  # Проверяем, что description не None и не пустая строка
            return ""
        if len(obj.description) < 48:
            return obj.description
        return obj.description[:48] + '...'  # сокращает длину текста до 48 символов + ...


# отображение через TabularInline
# class ProductInline(admin.TabularInline):
#     model = Order.products.through  # through - что продукты нужно вытащить через заказ


# отображение через StackedInline
class ProductInline(admin.StackedInline):
    model = Order.products.through


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):  # административная панель для заказов
    inlines = [
        ProductInline,
    ]  # отображение деталей на странице заказов(добавление, удаление, редактирование)

    # list_display = 'delivery_address', 'promocode', 'created_at', 'user'
    list_display = 'delivery_address', 'promocode', 'created_at', 'user_verbose'
    search_fields = ('delivery_address', 'promocode')

    def get_queryset(self, request):  # загрузка пользователей для одного заказа
        return Order.objects.select_related('user').prefetch_related('products')

    # фильтр для отображения имени или юзернейм
    def user_verbose(self, obj: Order) -> str:
        return obj.user.first_name or obj.user.username
