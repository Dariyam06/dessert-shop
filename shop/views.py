from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json

from .models import Product, Category, Order, Cart, CartItem, ChatMessage, Profile


# =================== БАСТЫ БЕТ ===================
def home(request):
    featured_products = Product.objects.filter(is_available=True)[:6]
    categories = Category.objects.all()
    return render(request, 'shop/home.html', {
        'featured_products': featured_products,
        'categories': categories,
    })


# =================== КАТАЛОГ ===================
def catalog(request):
    category_id = request.GET.get('category')
    categories = Category.objects.all()
    products = Product.objects.filter(is_available=True)
    selected_category = None
    if category_id:
        products = products.filter(category_id=category_id)
        selected_category = Category.objects.get(id=category_id)
    return render(request, 'shop/catalog.html', {
        'products': products,
        'categories': categories,
        'selected_category': selected_category,
    })


# =================== ӨНІМ БЕТІ ===================
def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk, is_available=True)
    return render(request, 'shop/product_detail.html', {'product': product})


# =================== КОРЗИНА ===================
@login_required
def cart(request):
    cart_obj, _ = Cart.objects.get_or_create(user=request.user)
    items = cart_obj.cartitem_set.all()
    return render(request, 'shop/cart.html', {
        'cart': cart_obj,
        'items': items,
    })


@login_required
def add_to_cart(request, pk):
    product = get_object_or_404(Product, pk=pk)
    cart_obj, _ = Cart.objects.get_or_create(user=request.user)
    item, created = CartItem.objects.get_or_create(cart=cart_obj, product=product)
    if not created:
        item.quantity += 1
        item.save()
    messages.success(request, f'"{product.name}" себетке қосылды!')
    return redirect('cart')


@login_required
def remove_from_cart(request, pk):
    item = get_object_or_404(CartItem, pk=pk, cart__user=request.user)
    item.delete()
    messages.success(request, 'Өнім себеттен өшірілді!')
    return redirect('cart')


# =================== ТАПСЫРЫС ===================
@login_required
def order(request):
    cart_obj, _ = Cart.objects.get_or_create(user=request.user)
    items = cart_obj.cartitem_set.all()

    if request.method == 'POST':
        name = request.POST.get('name')
        phone = request.POST.get('phone')
        email = request.POST.get('email', '')
        message_text = request.POST.get('message', '')
        total = cart_obj.get_total()

        new_order = Order.objects.create(
            user=request.user,
            customer_name=name,
            customer_phone=phone,
            customer_email=email,
            message=message_text,
            total_price=total,
        )

        # Email жіберу
        if email:
            try:
                send_mail(
                    subject='🍰 Тапсырысыңыз қабылданды — Sweet Cake',
                    message=f'Сәлем, {name}!\n\nТапсырыс #{new_order.id} қабылданды!\nСома: {total} ₸\n\nРахмет!',
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[email],
                    fail_silently=True,
                )
            except Exception:
                pass

        cart_obj.cartitem_set.all().delete()
        return redirect('order_success')

    return render(request, 'shop/order.html', {
        'cart': cart_obj,
        'items': items,
    })


def order_success(request):
    return render(request, 'shop/order_success.html')


# =================== ПРОФИЛЬ ===================
def register(request):
    if request.user.is_authenticated:
        return redirect('profile')

    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password1 = request.POST.get('password1')
        password2 = request.POST.get('password2')

        if password1 != password2:
            messages.error(request, 'Құпия сөздер сәйкес келмейді!')
        elif User.objects.filter(username=username).exists():
            messages.error(request, 'Бұл пайдаланушы аты бар!')
        else:
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password1
            )
            login(request, user)
            messages.success(request, 'Тіркелу сәтті!')
            return redirect('profile')

    return render(request, 'shop/register.html')


def login_view(request):
    if request.user.is_authenticated:
        return redirect('profile')

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)

        if user:
            login(request, user)
            messages.success(request, f'Қош келдіңіз, {username}!')
            return redirect('profile')
        else:
            messages.error(request, 'Логин немесе құпия сөз қате!')

    return render(request, 'shop/login.html')


def logout_view(request):
    logout(request)
    return redirect('home')


@login_required
def profile(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    profile_obj, created = Profile.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        if 'avatar' in request.FILES:
            profile_obj.avatar = request.FILES['avatar']
            profile_obj.save()
            messages.success(request, 'Профиль суреті сәтті жаңартылды!')
            return redirect('profile')

    return render(request, 'shop/profile.html', {'orders': orders})


# =================== AI ЧАТ-БОТ ===================
@login_required
def chatbot(request):
    chat_history = ChatMessage.objects.filter(
        user=request.user
    ).order_by('-created_at')[:20]
    return render(request, 'shop/chatbot.html', {
        'chat_history': reversed(list(chat_history))
    })


@login_required
@csrf_exempt
def chatbot_api(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        user_message = data.get('message', '')

        products = Product.objects.filter(is_available=True)[:10]
        products_text = '\n'.join([
            f"- {p.name}: {p.price}₸ ({p.category.name})"
            for p in products
        ])

        try:
            import anthropic
            client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)
            response = client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=500,
                system=f"""Сен Sweet Cake десерт дүкенінің AI көмекшісісің.
Тек қазақ тілінде жауап бер.
Өнімдер: {products_text}
Клиенттерге десерт таңдауға көмектес. Қысқа және достық жауап бер.""",
                messages=[{"role": "user", "content": user_message}]
            )
            bot_response = response.content[0].text

        except Exception:
            # API жоқ болса — қарапайым жауап
            message = user_message.lower()
            responses = {
                'торт': 'Бізде шоколадты, ванильді, жемісті торттар бар!',
                'танымал': 'Ең танымал десертіміз — Наполеон торты және Чизкейк!',
                'туған күн': 'Туған күнге арнайы торт жасаймыз!',
                'жеткізу': 'Иә, Алматы бойынша жеткізу бар. 1-2 сағат.',
                'баға': 'Торттар бағасы: 3000-15000 ₸. Каталогты қараңыз!',
                'сәлем': 'Сәлем! Қандай десерт іздеп жүрсіз?',
                'рахмет': 'Өтінемін! Басқа сұрағыңыз болса айтыңыз 😊',
            }
            bot_response = 'Кешіріңіз, түсінбедім. Басқаша сұрап көріңіз!'
            for key, resp in responses.items():
                if key in message:
                    bot_response = resp
                    break

        ChatMessage.objects.create(
            user=request.user,
            message=user_message,
            response=bot_response
        )

        return JsonResponse({'response': bot_response})

    return JsonResponse({'error': 'Қате'}, status=400)


# =================== КОНТАКТЫ ===================
def contacts(request):
    return render(request, 'shop/contacts.html')