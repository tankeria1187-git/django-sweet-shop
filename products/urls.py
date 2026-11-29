from django.urls import path
from . import views


urlpatterns = [
    # Главная страница и каталог
    path('', views.product_list, name='product_list'),
    path('category/<int:category_id>/', views.category_products, name='category_products'),
    path('manufacturer/<int:manufacturer_id>/', views.manufacturer_products, name='manufacturer_products'),
    path('about/', views.about, name='about'),

    # Корзина
    path('cart/', views.cart_detail, name='cart_detail'),
    path('cart/add/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/remove/<int:product_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('cart/update/<int:product_id>/', views.update_cart_quantity, name='update_cart_quantity'),
    # URL для применения промокода
    path('cart/apply-discount/', views.apply_discount, name='apply_discount'),
    # AJAX‑эндпоинт для обновления корзины
    path('ajax/update-cart/', views.ajax_update_cart, name='ajax_update_cart'),

    # Детальный просмотр товара
    path('product/<int:product_id>/', views.product_detail, name='product_detail'),

    # Заказы
    path('checkout/', views.checkout, name='checkout'),
    path('orders/', views.order_list, name='order_list'),
    path('orders/<int:order_id>/', views.order_detail, name='order_detail'),
]