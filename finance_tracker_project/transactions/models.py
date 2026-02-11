from django.db import models
from django.conf import settings

class Category(models.Model):
    TRANSACTION_TYPES = (
        ('INCOME', 'Income'),
        ('EXPENSE', 'Expense'),
    )
    
    name = models.CharField(max_length=100)
    type = models.CharField(max_length=10, choices=TRANSACTION_TYPES)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='categories')
    icon = models.CharField(max_length=50, default='category', help_text="Material Icon name")
    is_default = models.BooleanField(default=False)

    class Meta:
        verbose_name_plural = "Categories"
        unique_together = ('name', 'user', 'type')
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.type.title()})"

class Transaction(models.Model):
    TRANSACTION_TYPES = (
        ('INCOME', 'Income'),
        ('EXPENSE', 'Expense'),
    )

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='transactions')
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name='transactions')
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    type = models.CharField(max_length=10, choices=TRANSACTION_TYPES)
    description = models.TextField(blank=True)
    date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-date', '-created_at']

    def __str__(self):
        return f"{self.type}: {self.amount} on {self.date}"

# Signals to create default categories
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User

@receiver(post_save, sender=User)
def create_default_categories(sender, instance, created, **kwargs):
    if created:
        defaults = [
            ('Salary', 'INCOME', 'payments'),
            ('Business', 'INCOME', 'store'),
            ('Food', 'EXPENSE', 'restaurant'),
            ('Transport', 'EXPENSE', 'directions_car'),
            ('Bills', 'EXPENSE', 'receipt'),
            ('Shopping', 'EXPENSE', 'shopping_bag'),
            ('Savings', 'EXPENSE', 'savings'),
        ]
        for name, type_choice, icon in defaults:
            Category.objects.get_or_create(
                user=instance,
                name=name,
                type=type_choice,
                defaults={'icon': icon, 'is_default': True}
            )
