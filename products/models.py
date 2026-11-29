from django.db import models
from django.utils.text import slugify
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError


class Category(models.Model):
    """Модель категории товаров"""
    name = models.CharField(
        max_length=100,
        verbose_name="Название категории"
    )
    description = models.TextField(
        blank=True,
        verbose_name="Описание"
    )

    slug = models.SlugField(
        max_length=100,
        unique=True,
        default="",
        blank=True,
        verbose_name="URL-имя"
    )

    class Meta:
        verbose_name = "Категория"
        verbose_name_plural = "Категории"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Manufacturer(models.Model):
    """Модель производитель товаров"""
    name = models.CharField(
        max_length=100,
        verbose_name="Название"
    )

    country = models.CharField(
        max_length=50,
        verbose_name="Страна",
        blank=True,
        null=True
    )

    description = models.TextField(
        blank=True,
        verbose_name="Описание"
    )

    class Meta:
        verbose_name = "Производитель"
        verbose_name_plural = "Производители"

    def __str__(self):
        return self.name


class Product(models.Model):
    """Модель товара"""
    name = models.CharField(
        max_length=200,
        verbose_name="Название товара"
    )
    slug = models.SlugField(
        max_length=200,
        unique=True,
        default="",
        blank=True,
        verbose_name="URL-имя"
    )

    description = models.TextField(
        blank=True,
        verbose_name="Описание"
    )

    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name="Цена"
    )

    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name="products",
        verbose_name="Категория"
    )

    manufacturer = models.ForeignKey(
        Manufacturer,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="manufactured_products",
        verbose_name="Производитель"
    )

    image = models.ImageField(
        upload_to='products/',
        blank=True,
        null=True,
        verbose_name="Изображение"
    )
    
    stock = models.PositiveIntegerField(
        default=0,
        verbose_name="Количество на складе",
        help_text="Укажите количество доступных единиц товара"
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Дата создания"
    )

    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name="Дата изменения"
    )

    is_available = models.BooleanField(
        default=True,
        verbose_name="Доступен для продажи"
    )

    class Meta:
        verbose_name = "Товар"
        verbose_name_plural = "Товары"
        ordering = ["-created_at"]

    def save(self, *args, **kwargs):
        if not self.slug:
            original_slug = slugify(self.name)
            self.slug = original_slug
            # Проверяем уникальность
            counter = 1
            while Product.objects.filter(slug=self.slug).exists():
                self.slug = f"{original_slug}-{counter}"
                counter += 1
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name} - {self.price} руб."


class Discount(models.Model):
    """Модель промокода для скидки"""
    code = models.CharField(
        max_length=20,
        unique=True,
        verbose_name='Код скидки'
    )
    percentage = models.PositiveSmallIntegerField(
        verbose_name='Процент скидки',
        help_text='Введите число от 1 до 100'
    )
    is_active = models.BooleanField(
        default=True,
        verbose_name='Активен'
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата создания'
    )

    class Meta:
        verbose_name = 'Промокод'
        verbose_name_plural = 'Промокоды'

    def __str__(self):
        return f"{self.code} ({self.percentage}%)"

    def clean(self):
        if self.percentage < 1 or self.percentage > 100:
            raise ValidationError('Процент скидки должен быть от 1 до 100')
        
        
class Order(models.Model):
    """Модель заказа"""
    STATUS_CHOICES = [
        ('pending', 'Ожидает обработки'),
        ('processing', 'В обработке'),
        ('shipped', 'Отправлен'),
        ('delivered', 'Доставлен'),
        ('cancelled', 'Отменен'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="orders", verbose_name="Пользователь")
    first_name = models.CharField(max_length=50, verbose_name="Имя")
    last_name = models.CharField(max_length=50, verbose_name="Фамилия")
    email = models.EmailField(verbose_name="Email")
    address = models.TextField(verbose_name="Адрес доставки")
    phone = models.CharField(max_length=20, verbose_name="Телефон")
    created_at = models.DateTimeField(auto_now_add=True,verbose_name="Дата создания")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата обновления")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending", verbose_name="Статус")
    total_price = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name="Общая стоимость")
    notes = models.TextField(blank=True, verbose_name="Примечания к заказу")
    
    discount_applied = models.ForeignKey(
        Discount,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name='Применённый промокод'
    )
    
    def update_stock_on_order(self):
        """Обновляет остатки товаров при подтверждении заказа"""
        for item in self.items.all():
            product = item.product
            if product.stock >= item.quantity:
                product.stock -= item.quantity
                if product.stock == 0:
                    product.is_available = False
                product.save()
            else:
                raise ValidationError(
                    f"Недостаточно товара {product.name} на складе. "
                    f"Доступно: {product.stock}, требуется: {item.quantity}"
                )


    def restore_stock_on_cancel(self):
        """Восстанавливает остатки при отмене заказа"""
        for item in self.items.all():
            product = item.product
            product.stock += item.quantity
            if not product.is_available and product.stock > 0:
                product.is_available = True
            product.save()


    class Meta:
        verbose_name = "Заказ"
        verbose_name_plural = "Заказы"
        ordering = ['-created_at']

    def __str__(self):
        return f"Заказ №{self.id} - {self.user.username}"
    

class OrderItem(models.Model):
    """Модель позиции в заказе"""
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items", verbose_name="Заказ")
    product = models.ForeignKey(Product, on_delete=models.CASCADE, verbose_name="Товар")
    quantity = models.PositiveIntegerField(default=1, verbose_name="Количество")
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Цена за единицу")

    class Meta:
        verbose_name = "Позиция заказа"
        verbose_name_plural = "Позиции заказа"

    def __str__(self):
        return f"{self.product.name} - {self.quantity}"
    
    def get_total_price(self):
        """Общая стоимость позиции"""
        return self.quantity * self.price

