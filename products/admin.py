from django.contrib import admin
from .models import Category, Manufacturer, Product, Order, OrderItem, Discount


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    """Настройки админ-панели для категорий"""
    list_display = ("name", "description")
    list_filter = ("name",)
    search_fields = ("name", "description")


@admin.register(Manufacturer)
class ManufacturerAdmin(admin.ModelAdmin):
    list_display = ["name", "country"]
    search_fields = ["name", "country"]
    list_filter = ["country"]


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    """Настройки админ-панели для товаров"""
    list_display = (
        "name",
        "category",
        "price",
        "is_available",
        "stock",
        "created_at",
        "manufacturer"
    )
    list_editable = ("price", "is_available", "stock")
    list_filter = ("category", "is_available", "created_at", "manufacturer")
    search_fields = ("name", "description")
    readonly_fields = ("created_at", "updated_at")

    fieldsets = (
        ("Основная информация", {"fields": ("name", "description", "category", "manufacturer")}),
        ("Цена и доступность", {"fields": ("price", "is_available", "stock")}),
        ("Изображение", {"fields": ("image",)}),
        ("Даты", {"fields": ("created_at", "updated_at"), "classes": ("collapse",)}),
    )


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    """Настройки админ-панели для позиций заказа"""
    list_display = ("order", "product", "quantity", "price", "get_total_price")
    list_editable = ("quantity",)
    list_filter = ("order", "product")
    search_fields = ("product__name", "order__user__username")
    readonly_fields = ("get_total_price",)

    def get_total_price(self, obj):
        return obj.get_total_price()
    get_total_price.short_description = "Общая стоимость"


@admin.register(Discount)
class DiscountAdmin(admin.ModelAdmin):
    """Настройки админ-панели для промокодов"""
    list_display = ("code", "percentage", "is_active", "created_at")
    list_filter = ("is_active", "created_at")
    search_fields = ("code",)
    readonly_fields = ("created_at",)


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    """Настройки админ-панели для заказов"""
    list_display = ("id", "user", "status", "total_price", "created_at")
    list_filter = ("status", "created_at")
    search_fields = ("user__username", "email", "phone")
    readonly_fields = ("created_at", "updated_at")