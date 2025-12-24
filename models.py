from django.db import models

# models.py
from django.db import models
from django.utils.text import slugify
from django.urls import reverse

class Category(models.Model):
    """Модель категории товаров"""
    name = models.CharField(max_length=100)
    slug = models.SlugField(max_length=110, unique=True)
    
    class Meta:
        verbose_name = 'Категория'
        verbose_name_plural = 'Категории'
        ordering = ['name']
    
    def str(self):
        return self.name

class Product(models.Model):
    """Модель товара"""
    name = models.CharField(
        max_length=200,
        verbose_name='Название товара'
    )
    slug = models.SlugField(
        max_length=220,
        unique=True,
        verbose_name='URL'
    )
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name='Цена'
    )
    description = models.TextField(
        blank=True,
        verbose_name='Описание'
    )
    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name='products',
        verbose_name='Категория'
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата создания'
    )
    in_stock = models.PositiveIntegerField(
        default=0,
        verbose_name='Количество в наличии'
    )
    is_available = models.BooleanField(
        default=True,
        verbose_name='Доступен для заказа'
    )

    class Meta:
        verbose_name = 'Товар'
        verbose_name_plural = 'Товары'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['-created_at']),
            models.Index(fields=['category']),
        ]

    def str(self):
        return f"{self.name} - {self.price} руб."

    def save(self, *args, **kwargs):
        """Автоматическое создание slug при сохранении"""
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        """Получение абсолютного URL товара"""
        return reverse('product_detail', kwargs={'slug': self.slug})

    @property
    def is_in_stock(self):
        """Проверка наличия товара на складе"""
        return self.in_stock > 0

    def reduce_stock(self, quantity):
        """Уменьшение количества товара на складе"""
        if quantity <= self.in_stock:
            self.in_stock -= quantity
            self.save()
            return True
        return False