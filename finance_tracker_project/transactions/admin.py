from django.contrib import admin
from .models import Category, Transaction

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'type', 'user', 'is_default')
    list_filter = ('type', 'is_default')
    search_fields = ('name',)

@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ('date', 'user', 'category', 'amount', 'type')
    list_filter = ('type', 'date', 'category')
    search_fields = ('description',)
