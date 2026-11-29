from decimal import Decimal
from django.conf import settings
from django.utils.translation import gettext_lazy as _
from .models import Discount, Product


class Cart:
    def __init__(self, request):
        """Инициализация корзины из сессии"""
        self.session = request.session
        cart = self.session.get(settings.CART_SESSION_ID)
        if not cart:
            # Создаём пустую корзину в сессии
            cart = self.session[settings.CART_SESSION_ID] = {}
        self.cart = cart

    def add(self, product, quantity=1, update_quantity=False):
        """Добавление товара в корзину или обновление его количества"""
        product_id = str(product.id)
        price = str(product.price)

        if product_id not in self.cart:
            self.cart[product_id] = {
                'quantity': 0,
                'price': price
            }

        if update_quantity:
            self.cart[product_id]['quantity'] = quantity
        else:
            self.cart[product_id]['quantity'] += quantity

        self.save()

    def save(self):
        """Сохранение корзины в сессии"""
        self.session[settings.CART_SESSION_ID] = self.cart
        # Отмечаем сессию как изменённую
        self.session.modified = True

    def remove(self, product):
        """Удаление товара из корзины"""
        product_id = str(product.id)

        if product_id in self.cart:
            del self.cart[product_id]
            self.save()

    def update_quantity(self, product, quantity):
        """Обновление количества товара"""
        product_id = str(product.id)

        if product_id in self.cart:
            self.cart[product_id]['quantity'] = quantity
            self.save()

    def get_items(self):
        """Получение товаров корзины с полной информацией о продуктах"""
        product_ids = self.cart.keys()
        # Получаем объекты продуктов
        products = Product.objects.filter(id__in=product_ids)
        cart_items = []

        for product in products:
            cart_items.append({
                'product': product,
                'quantity': self.cart[str(product.id)]['quantity'],
                'price': Decimal(self.cart[str(product.id)]['price']),
                'total_price': (
                    Decimal(self.cart[str(product.id)]['price']) *
                    self.cart[str(product.id)]['quantity']
                )
            })

        return cart_items

    def get_total_quantity(self):
        """Общее количество товаров в корзине"""
        return sum(item['quantity'] for item in self.cart.values())

    def get_total_price(self):
        """Общая стоимость товаров в корзине без учёта скидки"""
        total = sum(
            Decimal(item['price']) * item['quantity']
            for item in self.cart.values()
        )
        return total

    def get_discount_amount(self):
        """Сумма скидки по промокоду"""
        applied_discount_code = self.session.get('applied_discount', '')
        if applied_discount_code:
            try:
                discount = Discount.objects.get(
                    code=applied_discount_code,
                    is_active=True
                )
                total_price = self.get_total_price()
                return total_price * discount.percentage / 100
            except Discount.DoesNotExist:
                pass
        return Decimal('0')

    def get_final_price(self):
        """Итоговая цена со скидкой"""
        total_price = self.get_total_price()
        discount_amount = self.get_discount_amount()
        return total_price - discount_amount

    def clear(self):
        """Очистка корзины"""
        del self.session[settings.CART_SESSION_ID]
        self.session.modified = True

    def to_ajax_response(self):
        """Подготовка данных для AJAX‑ответа"""
        return {
            'cart_items': [
                {
                    'product_id': item['product'].id,
                    'name': item['product'].name,
                    'quantity': item['quantity'],
                    'price': float(item['price']),
                    'total_price': float(item['total_price'])
                }
                for item in self.get_items()
            ],
            'cart_total_quantity': self.get_total_quantity(),
            'cart_total_price': float(self.get_total_price()),
            'final_price': float(self.get_final_price()),
            'discount_amount': float(self.get_discount_amount()),
            'applied_discount': self.session.get('applied_discount', '')
        }
