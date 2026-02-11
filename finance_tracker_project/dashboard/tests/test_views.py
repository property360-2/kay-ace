from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from transactions.models import Category, Transaction
from decimal import Decimal
from django.utils import timezone
import datetime

User = get_user_model()

class DashboardViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='StrongPassword123!')
        self.client = Client()
        self.client.login(username='testuser', password='StrongPassword123!')
        
        # Categories are created by signal, get them
        self.salary_cat = Category.objects.get(user=self.user, name='Salary', type='INCOME')
        self.food_cat = Category.objects.get(user=self.user, name='Food', type='EXPENSE')
        
        # Create some transactions
        self.today = timezone.now().date()
        
        # Income
        Transaction.objects.create(
            user=self.user,
            category=self.salary_cat,
            amount=Decimal('5000.00'),
            type='INCOME',
            date=self.today
        )
        
        # Expense
        Transaction.objects.create(
            user=self.user,
            category=self.food_cat,
            amount=Decimal('100.00'),
            type='EXPENSE',
            date=self.today,
            description='Lunch'
        )

    def test_dashboard_access_authenticated(self):
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'dashboard/index.html')

    def test_dashboard_access_unauthenticated(self):
        self.client.logout()
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse('login'), response.url)

    def test_dashboard_stats_calculation(self):
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.context['current_balance'], Decimal('4900.00'))
        self.assertEqual(response.context['monthly_income'], Decimal('5000.00'))
        self.assertEqual(response.context['monthly_expense'], Decimal('100.00'))
        
    def test_recent_transactions_display(self):
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(len(response.context['recent_transactions']), 2)
        self.assertContains(response, 'Lunch')
        self.assertContains(response, '100.00')

    def test_category_breakdown(self):
        response = self.client.get(reverse('dashboard'))
        breakdown = list(response.context['category_breakdown'])
        self.assertEqual(len(breakdown), 1)
        self.assertEqual(breakdown[0]['category__name'], 'Food')
        self.assertEqual(breakdown[0]['total'], Decimal('100.00'))

    def test_savings_rate(self):
        response = self.client.get(reverse('dashboard'))
        # (5000 - 100) / 5000 * 100 = 98.0
        self.assertEqual(response.context['savings_rate'], 98.0)
