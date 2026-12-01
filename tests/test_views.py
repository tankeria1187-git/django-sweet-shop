import json
from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from products.models import Category, Discount, Order, Product


class ProductListViewTest(TestCase):
    def setUp(self):
        self.category = Category.objects.create(name="Конфеты")
        self.product = Product.objects.create(
            name="Конфеты Элен",
            price=Decimal("249.00"),
            category=self.category,
            stock=10,
        )

    def test_list_200(self):
        response = self.client.get(reverse("product_list"))
        self.assertEqual(response.status_code, 200)

    def test_search_cyrillic_case_insensitive(self):
        response = self.client.get(reverse("product_list"), {"q": "элен"})
        self.assertContains(response, "Конфеты Элен")

    def test_search_no_match(self):
        response = self.client.get(reverse("product_list"), {"q": "нет такого"})
        self.assertNotContains(response, "Конфеты Элен")


class CartViewTest(TestCase):
    def setUp(self):
        self.category = Category.objects.create(name="Конфеты")
        self.product = Product.objects.create(
            name="Товар",
            price=Decimal("100.00"),
            category=self.category,
            stock=10,
        )

    def test_add_to_cart_post(self):
        response = self.client.post(
            reverse("add_to_cart", args=[self.product.id]),
            {"quantity": 2},
        )
        self.assertEqual(response.status_code, 302)
        cart = self.client.session.get("cart", {})
        self.assertEqual(cart[str(self.product.id)]["quantity"], 2)

    def test_cart_detail_shows_product(self):
        self.client.post(reverse("add_to_cart", args=[self.product.id]), {"quantity": 1})
        response = self.client.get(reverse("cart_detail"))
        self.assertContains(response, "Товар")


class CheckoutViewTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="test", password="pass")
        self.category = Category.objects.create(name="Конфеты")
        self.product = Product.objects.create(
            name="Товар",
            price=Decimal("100.00"),
            category=self.category,
            stock=10,
        )

    def test_checkout_requires_login(self):
        response = self.client.get(reverse("checkout"))
        self.assertEqual(response.status_code, 302)
        self.assertIn("/accounts/login/", response.url)

    def test_checkout_creates_order_and_decreases_stock(self):
        self.client.login(username="test", password="pass")
        self.client.post(reverse("add_to_cart", args=[self.product.id]), {"quantity": 2})
        response = self.client.post(reverse("checkout"), {
            "first_name": "Иван",
            "last_name": "Иванов",
            "email": "test@example.com",
            "phone": "+70000000000",
            "address": "Адрес",
            "notes": "",
        })
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Order.objects.count(), 1)
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 8)


class ApplyDiscountViewTest(TestCase):
    def setUp(self):
        Discount.objects.create(code="ЛЕТО", percentage=20)

    def test_valid_code(self):
        response = self.client.post(
            reverse("apply_discount"),
            data=json.dumps({"code": "ЛЕТО"}),
            content_type="application/json",
        )
        data = response.json()
        self.assertEqual(data["status"], "success")

    def test_invalid_code(self):
        response = self.client.post(
            reverse("apply_discount"),
            data=json.dumps({"code": "НЕТ"}),
            content_type="application/json",
        )
        data = response.json()
        self.assertEqual(data["status"], "error")