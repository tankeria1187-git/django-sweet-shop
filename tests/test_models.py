from decimal import Decimal

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.test import TestCase

from products.models import Category, Discount, Order, OrderItem, Product


class ProductModelTest(TestCase):
    def setUp(self):
        self.category = Category.objects.create(name="Конфеты")
        self.product = Product.objects.create(
            name="Конфеты Элен",
            price=Decimal("249.00"),
            category=self.category,
            stock=10,
        )

    def test_str(self):
        self.assertIn("Конфеты Элен", str(self.product))


class DiscountModelTest(TestCase):
    def test_valid_percentage(self):
        discount = Discount(code="ЛЕТО", percentage=20)
        discount.full_clean()  # не должно бросить

    def test_percentage_zero_raises(self):
        discount = Discount(code="ZERO", percentage=0)
        with self.assertRaises(ValidationError):
            discount.full_clean()

    def test_percentage_over_100_raises(self):
        discount = Discount(code="OVER", percentage=101)
        with self.assertRaises(ValidationError):
            discount.full_clean()


class OrderModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="test", password="pass")
        self.category = Category.objects.create(name="Конфеты")
        self.product = Product.objects.create(
            name="Товар",
            price=Decimal("100.00"),
            category=self.category,
            stock=5,
        )
        self.order = Order.objects.create(
            user=self.user,
            first_name="Иван",
            last_name="Иванов",
            email="test@example.com",
            address="Адрес",
            phone="+70000000000",
            total_price=Decimal("200.00"),
        )
        self.item = OrderItem.objects.create(
            order=self.order,
            product=self.product,
            quantity=2,
            price=self.product.price,
        )

    def test_order_item_total_price(self):
        self.assertEqual(self.item.get_total_price(), Decimal("200.00"))

    def test_update_stock_on_order(self):
        self.order.update_stock_on_order()
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 3)

    def test_update_stock_zero_sets_unavailable(self):
        self.item.quantity = 5
        self.item.save()
        self.order.update_stock_on_order()
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 0)
        self.assertFalse(self.product.is_available)

    def test_update_stock_not_enough_raises(self):
        self.item.quantity = 10
        self.item.save()
        with self.assertRaises(ValidationError):
            self.order.update_stock_on_order()
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 5)  # не изменился