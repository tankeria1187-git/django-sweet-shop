from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse, Http404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.db.models import Sum, Count
from django.core.paginator import Paginator
from .models import Product, Category, Manufacturer, Order, OrderItem, Discount
from .cart import Cart
from django.urls import reverse
import json
from django.utils import timezone


def home(request):
    """Главная страница с шаблоном"""
    popular_products = Product.objects.filter(is_available=True)[:4]
    context = {
        'popular_products': popular_products,
    }
    return render(request, 'home.html', context)


def product_list(request):
    """Список всех товаров с шаблоном"""
    products = Product.objects.filter(is_available=True)

    # Поиск (в Python, чтобы кириллица не зависела от SQLite)
    search_query = request.GET.get('q', '').strip()
    if search_query:
        q = search_query.lower()
        products = [p for p in products if q in p.name.lower()]

    # Сортировка
    sort = request.GET.get('sort', '-created_at')
    valid_sorts = ['name', 'price', '-price', '-created_at']
    if sort in valid_sorts:
        if isinstance(products, list):
            reverse = sort.startswith('-')
            key = sort.lstrip('-')
            if key == 'name':
                products.sort(key=lambda p: p.name.lower(), reverse=reverse)
            elif key == 'price':
                products.sort(key=lambda p: p.price, reverse=reverse)
            elif key == 'created_at':
                products.sort(key=lambda p: p.created_at, reverse=reverse)
        else:
            products = products.order_by(sort)

    # Пагинация
    paginator = Paginator(products, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'products': page_obj,
        'search_query': search_query,
        'page_obj': page_obj,
    }
    return render(request, 'products/product_list.html', context)


def category_products(request, category_id):
    """Товары категории с поиском, сортировкой и пагинацией"""
    category = get_object_or_404(Category, id=category_id)
    products = Product.objects.filter(category=category, is_available=True)

    # Поиск (в Python, чтобы кириллица не зависела от SQLite)
    search_query = request.GET.get('q', '').strip()
    if search_query:
        q = search_query.lower()
        products = [p for p in products if q in p.name.lower()]

    # Сортировка
    sort = request.GET.get('sort', '-created_at')
    valid_sorts = ['name', 'price', '-price', '-created_at']
    if sort in valid_sorts:
        if isinstance(products, list):
            reverse = sort.startswith('-')
            key = sort.lstrip('-')
            if key == 'name':
                products.sort(key=lambda p: p.name.lower(), reverse=reverse)
            elif key == 'price':
                products.sort(key=lambda p: p.price, reverse=reverse)
            elif key == 'created_at':
                products.sort(key=lambda p: p.created_at, reverse=reverse)
        else:
            products = products.order_by(sort)

    # Пагинация
    paginator = Paginator(products, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'category': category,
        'products': page_obj,
        'search_query': search_query,
        'page_obj': page_obj,
    }
    return render(request, 'products/category_products.html', context)


def manufacturer_products(request, manufacturer_id):
    """Товары производителя с поиском, сортировкой и пагинацией"""
    manufacturer = get_object_or_404(Manufacturer, id=manufacturer_id)
    products = Product.objects.filter(manufacturer=manufacturer, is_available=True)

    # Поиск (в Python, чтобы кириллица не зависела от SQLite)
    search_query = request.GET.get('q', '').strip()
    if search_query:
        q = search_query.lower()
        products = [p for p in products if q in p.name.lower()]

    # Сортировка
    sort = request.GET.get('sort', '-created_at')
    valid_sorts = ['name', 'price', '-price', '-created_at']
    if sort in valid_sorts:
        if isinstance(products, list):
            reverse = sort.startswith('-')
            key = sort.lstrip('-')
            if key == 'name':
                products.sort(key=lambda p: p.name.lower(), reverse=reverse)
            elif key == 'price':
                products.sort(key=lambda p: p.price, reverse=reverse)
            elif key == 'created_at':
                products.sort(key=lambda p: p.created_at, reverse=reverse)
        else:
            products = products.order_by(sort)

    # Пагинация
    paginator = Paginator(products, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'manufacturer': manufacturer,
        'products': page_obj,
        'search_query': search_query,
        'page_obj': page_obj,
    }
    return render(request, 'products/manufacturer_products.html', context)


def about(request):
    """Страница о нас"""
    return render(request, 'products/about.html')


def product_detail(request, product_id):
    """Детальная страница товара"""
    product = get_object_or_404(Product, id=product_id, is_available=True)
    context = {
        'product': product
    }
    return render(request, 'products/product_detail.html', context)


def add_to_cart(request, product_id):
    """Добавление товара в корзину с редиректом на текущую страницу"""
    product = get_object_or_404(Product, id=product_id, is_available=True)
    cart = Cart(request)
    quantity = int(request.POST.get("quantity", 1))
    cart.add(product, quantity)

    message = f'Товар "{product.name}" добавлен в корзину'
    messages.success(request, message)

    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'success': True,
            'cart_total_quantity': cart.get_total_quantity(),
            'message': message
        })

    next_url = request.META.get('HTTP_REFERER')
    if not next_url:
        category = product.category
        next_url = reverse('category_products', kwargs={'category_id': category.id})

    return redirect(next_url)


def remove_from_cart(request, product_id):
    """Удаление товара из корзины"""
    product = get_object_or_404(Product, id=product_id, is_available=True)
    cart = Cart(request)
    cart.remove(product)
    messages.success(request, f'Товар "{product.name}" удалён из корзины')
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'success': True,
            'cart_total_quantity': cart.get_total_quantity(),
            'message': f'Товар "{product.name}" удалён из корзины'
        })
    return redirect('cart_detail')


def update_cart_quantity(request, product_id):
    """Обновление количества товара в корзине"""
    if request.method == "POST":
        product = get_object_or_404(Product, id=product_id, is_available=True)
        cart = Cart(request)
        quantity = int(request.POST.get("quantity", 1))
        cart.update_quantity(product, quantity)
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            cart_total = cart.get_total_price()
            item_total = float(product.price) * quantity
            return JsonResponse({
                'success': True,
                'cart_total_quantity': cart.get_total_quantity(),
                'cart_total_price': cart_total,
                'item_total_price': item_total,
                'message': "Количество обновлено"
            })
    return redirect('cart_detail')


def cart_detail(request):
    """Детальная страница корзины"""
    cart = Cart(request)
    cart_items = cart.get_items()
    total_price = cart.get_total_price()
    final_price = cart.get_final_price()
    discount_amount = cart.get_discount_amount()
    applied_discount_code = cart.session.get('applied_discount', '')
    context = {
        'cart_items': cart_items,
        'total_price': total_price,
        'final_price': final_price,
        'discount_amount': discount_amount,
        'applied_discount_code': applied_discount_code,
        'cart_total_quantity': cart.get_total_quantity(),
    }
    return render(request, 'products/cart_detail.html', context)


@login_required
def checkout(request):
    """Оформление заказа"""
    cart = Cart(request)
    cart_items = cart.get_items()
    if not cart_items:
        messages.warning(request, "Ваша корзина пустая!")
        return redirect('product_list')
    if request.method == "POST":
        # Создаём заказ с итоговой ценой со скидкой
        order = Order.objects.create(
            user=request.user,
            first_name=request.POST.get("first_name"),
            last_name=request.POST.get("last_name"),
            email=request.POST.get("email"),
            address=request.POST.get("address"),
            phone=request.POST.get("phone"),
            total_price=cart.get_final_price(),
            notes=request.POST.get("notes", ""),
        )
        # Очищаем промокод из сессии после оформления заказа
        if 'applied_discount' in cart.session:
            del cart.session['applied_discount']

        for item in cart_items:
            OrderItem.objects.create(
                order=order,
                product=item['product'],
                quantity=item['quantity'],
                price=item['product'].price
            )

        # Списываем товары со склада; при нехватке — откатываем заказ
        try:
            order.update_stock_on_order()
        except ValidationError as e:
            order.delete()
            messages.error(request, e.messages[0])
            return redirect('cart_detail')

        # Очищаем корзину
        cart.clear()
        messages.success(request, f"Заказ №{order.id} успешно сформирован!")
        return redirect('order_detail', order_id=order.id)

    # Подготовка начальных данных для формы
    initial_data = {}
    if request.user.is_authenticated:
        initial_data = {
            'first_name': request.user.first_name,
            'last_name': request.user.last_name,
            'email': request.user.email,
        }

    applied_discount_code = cart.session.get('applied_discount', '')

    context = {
        'cart_items': cart_items,
        'total_price': cart.get_final_price(),
        'initial_data': initial_data,
        'applied_discount_code': applied_discount_code,
    }
    return render(request, 'products/checkout.html', context)


@login_required
def order_detail(request, order_id):
    """Детальная страница заказа"""
    try:
        order = get_object_or_404(Order, id=order_id, user=request.user)
        context = {
            'order': order,
            'order_items': order.items.all()
        }
        return render(request, 'products/order_detail.html', context)
    except Http404:
        messages.error(request, "Заказ не найден или у вас нет доступа к нему.")
        return redirect('order_list')


@login_required
def order_list(request):
    """Список заказов пользователя"""
    orders = Order.objects.filter(user=request.user).order_by('-created_at')

    stats = orders.aggregate(
        total_orders=Count('id'),
        total_spent=Sum('total_price')
    )

    paginator = Paginator(orders, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'orders': page_obj,
        'page_obj': page_obj,
        'stats': stats
    }
    return render(request, 'products/order_list.html', context)


def ajax_update_cart(request):
    """Обновление корзины через AJAX"""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            product_id = data.get('product_id')
            quantity = int(data.get('quantity', 1))

            cart = Cart(request)

            if quantity <= 0:
                product = Product.objects.get(id=product_id)
                cart.remove(product)
                message = 'Товар удалён из корзины'
            else:
                product = Product.objects.get(id=product_id)
                cart.update_quantity(product, quantity)
                message = 'Количество обновлено'

            response_data = cart.to_ajax_response()
            response_data['message'] = message

            return JsonResponse(response_data)

        except Product.DoesNotExist:
            return JsonResponse({
                'status': 'error',
                'error': 'Товар не найден'
            })
        except ValueError as e:
            return JsonResponse({
                'status': 'error',
                'error': f'Некорректное значение количества: {str(e)}'
            })
        except Exception as e:
            return JsonResponse({
                'status': 'error',
                'error': str(e)
            })
    else:
        return JsonResponse({
            'status': 'error',
            'error': 'Неверный метод запроса'
        })


def apply_discount(request):
    if request.method != 'POST':
        return JsonResponse({
            'status': 'error',
            'message': 'Неверный метод запроса'
        }, status=405)

    try:
        data = json.loads(request.body)
        code = data.get('code', '').strip()

        if not code:
            return JsonResponse({
                'status': 'error',
                'message': 'Введите промокод'
            })

        try:
            discount = Discount.objects.get(code=code, is_active=True)

            request.session['applied_discount'] = code
            cart = Cart(request)
            final_price = cart.get_final_price()
            discount_amount = cart.get_discount_amount()

            response_data = {
                'status': 'success',
                'message': f'Промокод {code} применён! Скидка {discount.percentage}%',
                'discount_percentage': discount.percentage,
                'final_price': final_price,
                'discount_amount': discount_amount
            }
            return JsonResponse(response_data)
        except Discount.DoesNotExist:
            return JsonResponse({
                'status': 'error',
                'message': 'Промокод недействителен или неактивен'
            })
    except json.JSONDecodeError:
        return JsonResponse({'status': 'error', 'message': 'Ошибка данных'}, status=400)
    except Exception as e:
        print(f"Error in apply_discount: {e}")
        return JsonResponse({'status': 'error', 'message': str(e)}, status=500)