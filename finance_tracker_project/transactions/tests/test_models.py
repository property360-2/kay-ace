from django.test import TestCase
from django.contrib.auth import get_user_model
from transactions.models import Category, Transaction
from django.utils import timezone
from decimal import Decimal

User = get_user_model()

class CategoryModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='password123')

    def test_category_creation(self):
        category = Category.objects.create(
            name='Travel',
            type='EXPENSE',
            user=self.user,
            icon='flight'
        )
        self.assertEqual(str(category), 'Travel (Expense)')
        self.assertEqual(category.name, 'Travel')
        self.assertEqual(category.type, 'EXPENSE')
        self.assertEqual(category.user, self.user)

    def test_default_categories_creation_signal(self):
        # Default categories should be created via signal when a user is created
        # In setUp, we created 'testuser'. Let's check if defaults exist.
        default_categories = Category.objects.filter(user=self.user, is_default=True)
        self.assertTrue(default_categories.exists())
        self.assertEqual(default_categories.count(), 7)
        
        salary_cat = default_categories.get(name='Salary')
        self.assertEqual(salary_cat.type, 'INCOME')

class TransactionModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='password123')
        # 'Food' is created by default signals, so we just get it
        self.category = Category.objects.get(
            name='Food',
            type='EXPENSE',
            user=self.user
        )

    def test_transaction_creation(self):
        date = timezone.now().date()
        transaction = Transaction.objects.create(
            user=self.user,
            category=self.category,
            amount=Decimal('50.00'),
            type='EXPENSE',
            date=date,
            description='Lunch'
        )
        self.assertEqual(str(transaction), f"EXPENSE: 50.00 on {date}")
        self.assertEqual(transaction.amount, Decimal('50.00'))
        self.assertEqual(transaction.description, 'Lunch')
        self.assertEqual(transaction.user, self.user)
