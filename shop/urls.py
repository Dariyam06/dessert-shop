from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('catalog/', views.catalog, name='catalog'),
    path('product/<int:pk>/', views.product_detail, name='product_detail'),
    path('cart/', views.cart, name='cart'),
    path('cart/add/<int:pk>/', views.add_to_cart, name='add_to_cart'),
    path('cart/remove/<int:pk>/', views.remove_from_cart, name='remove_from_cart'),
    path('order/', views.order, name='order'),
    path('order/success/', views.order_success, name='order_success'),
    path('profile/', views.profile, name='profile'),
    path('profile/login/', views.login_view, name='login'),
    path('profile/register/', views.register, name='register'),
    path('profile/logout/', views.logout_view, name='logout'),
    path('chatbot/', views.chatbot, name='chatbot'),
    path('chatbot/api/', views.chatbot_api, name='chatbot_api'),
    path('contacts/', views.contacts, name='contacts'),  # ← ЖАЛ
]