from .models import Category
from .cart import Cart


def categories(request):
    """Добавляет список категорий в контекст всех шаблонов"""
    return {
        'categories': Category.objects.all()
    }


def cart(request):
    """Добавляет количество товаров в корзине в контекст всех шаблонов"""
    return {
        'cart_total_quantity': Cart(request).get_total_quantity()
    }