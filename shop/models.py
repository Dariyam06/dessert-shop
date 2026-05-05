from django.db import models
from django.contrib.auth.models import User


class Category(models.Model):
    name = models.CharField(max_length=100, verbose_name="Категория атауы")

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Категория"
        verbose_name_plural = "Категориялар"


class Product(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE, verbose_name="Категория")
    name = models.CharField(max_length=200, verbose_name="Өнім атауы")
    description = models.TextField(verbose_name="Сипаттама", blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Баға (₸)")
    image = models.ImageField(upload_to='products/', verbose_name="Сурет", blank=True, null=True)
    is_available = models.BooleanField(default=True, verbose_name="Қолжетімді")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} — {self.price}₸"

    class Meta:
        verbose_name = "Өнім"
        verbose_name_plural = "Өнімдер"


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, verbose_name="Пайдаланушы")
    avatar = models.ImageField(upload_to='avatars/', verbose_name="Профиль суреті", blank=True, null=True)
    phone = models.CharField(max_length=20, blank=True, verbose_name="Телефон")

    def __str__(self):
        return f"{self.user.username} профилі"

    class Meta:
        verbose_name = "Профиль"
        verbose_name_plural = "Профильдер"


class Cart(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, verbose_name="Пайдаланушы")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} корзинасы"

    def get_total(self):
        return sum(item.get_total_price() for item in self.cartitem_set.all())

    class Meta:
        verbose_name = "Корзина"
        verbose_name_plural = "Корзиналар"


class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE, verbose_name="Өнім")
    quantity = models.PositiveIntegerField(default=1, verbose_name="Саны")

    def get_total_price(self):
        return self.product.price * self.quantity

    def __str__(self):
        return f"{self.product.name} x{self.quantity}"

    class Meta:
        verbose_name = "Корзина өнімі"
        verbose_name_plural = "Корзина өнімдері"


class Order(models.Model):
    STATUS_CHOICES = [
        ('new', 'Жаңа'),
        ('processing', 'Өңделуде'),
        ('delivered', 'Жеткізілді'),
        ('cancelled', 'Бас тартылды'),
    ]
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Пайдаланушы")
    customer_name = models.CharField(max_length=200, verbose_name="Клиент аты")
    customer_phone = models.CharField(max_length=20, verbose_name="Телефон")
    customer_email = models.EmailField(verbose_name="Email", blank=True)
    message = models.TextField(verbose_name="Хабарлама", blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='new', verbose_name="Статус")
    total_price = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name="Жалпы баға")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.customer_name} — {self.created_at.strftime('%d.%m.%Y')}"

    class Meta:
        verbose_name = "Тапсырыс"
        verbose_name_plural = "Тапсырыстар"


class ChatMessage(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Пайдаланушы")
    message = models.TextField(verbose_name="Хабарлама")
    response = models.TextField(verbose_name="Жауап")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username}: {self.message[:50]}"

    class Meta:
        verbose_name = "Чат хабарламасы"
        verbose_name_plural = "Чат хабарламалары"