from decimal import Decimal

from django.contrib.sessions.middleware import SessionMiddleware
from django.test import RequestFactory, TestCase

from products.cart import Cart
from products.models import Category, Discount, Product


class CartTest(TestCase):
    def setUp(self):
        self.factory = RequestFactory()
        self.category = Category.objects.create(name="Конфеты")
        self.product = Product.objects.create(
            name="Товар",
            price=Decimal("100.00"),
            category=self.category,
            stock=10,
        )
        self.product2 = Product.objects.create(
            name="Товар 2",
            price=Decimal("50.00"),
            category=self.category,
            stock=10,
        )

    def _get_cart(self):
        request = self.factory.get("/")
        middleware = SessionMiddleware(lambda r: None)
        middleware.process_request(request)
        request.session.save()
        return Cart(request)

    def test_add_increases_quantity(self):
        cart = self._get_cart()
        cart.add(self.product, 2)
        cart.add(self.product, 3)
        self.assertEqual(cart.get_total_quantity(), 5)

    def test_remove(self):
        cart = self._get_cart()
        cart.add(self.product, 2)
        cart.remove(self.product)
        self.assertEqual(cart.get_total_quantity(), 0)

    def test_update_quantity(self):
        cart = self._get_cart()
        cart.add(self.product, 1)
        cart.update_quantity(self.product, 5)
        self.assertEqual(cart.get_total_quantity(), 5)

    def test_total_price(self):
        cart = self._get_cart()
        cart.add(self.product, 2)   # 200
        cart.add(self.product2, 1)  # 50
        self.assertEqual(cart.get_total_price(), Decimal("250.00"))

    def test_final_price_with_discount(self):
        Discount.objects.create(code="ЛЕТО", percentage=20)
        cart = self._get_cart()
        cart.add(self.product, 2)  # 200
        cart.session["applied_discount"] = "ЛЕТО"
        cart.session.save()
        self.assertEqual(cart.get_final_price(), Decimal("160.00"))

    