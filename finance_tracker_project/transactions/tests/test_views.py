from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from transactions.models import Category, Transaction
from audit.models import ActivityLog
from decimal import Decimal
from django.utils import timezone

User = get_user_model()

class TransactionViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='password123')
        self.other_user = User.objects.create_user(username='otheruser', password='password123')
        self.client = Client()
        self.client.login(username='testuser', password='password123')
        
        self.category = Category.objects.get(user=self.user, name='Food')
        self.transaction = Transaction.objects.create(
            user=self.user,
            category=self.category,
            amount=Decimal('25.50'),
            type='EXPENSE',
            date=timezone.now().date(),
            description='Dinner'
        )

    def test_transaction_list_view(self):
        response = self.client.get(reverse('transaction_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Dinner')
        self.assertContains(response, '25.50')

    def test_transaction_list_filter_user(self):
        # Create a transaction for another user
        other_cat = Category.objects.get(user=self.other_user, name='Food')
        Transaction.objects.create(
            user=self.other_user,
            category=other_cat,
            amount=Decimal('100.00'),
            type='EXPENSE',
            date=timezone.now().date(),
            description='Secret Lunch'
        )
        
        response = self.client.get(reverse('transaction_list'))
        self.assertNotContains(response, 'Secret Lunch')
        self.assertNotContains(response, '100.00')

    def test_transaction_create_view_get(self):
        response = self.client.get(reverse('transaction_create'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'transactions/form.html')

    def test_transaction_create_view_post(self):
        data = {
            'category': self.category.id,
            'amount': '15.00',
            'type': 'EXPENSE',
            'date': timezone.now().date().isoformat(),
            'description': 'Snack'
        }
        response = self.client.post(reverse('transaction_create'), data)
        self.assertEqual(response.status_code, 302) # Redirect to dashboard
        self.assertTrue(Transaction.objects.filter(description='Snack').exists())
        
        # Check ActivityLog
        self.assertTrue(ActivityLog.objects.filter(
            user=self.user, 
            action="Created Transaction"
        ).exists())

    def test_transaction_edit_view_get(self):
        url = reverse('transaction_edit', kwargs={'pk': self.transaction.pk})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Dinner')

    def test_transaction_edit_view_post(self):
        url = reverse('transaction_edit', kwargs={'pk': self.transaction.pk})
        data = {
            'category': self.category.id,
            'amount': '30.00',
            'type': 'EXPENSE',
            'date': self.transaction.date.isoformat(),
            'description': 'Updated Dinner'
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 302)
        self.transaction.refresh_from_db()
        self.assertEqual(self.transaction.amount, Decimal('30.00'))
        self.assertEqual(self.transaction.description, 'Updated Dinner')

    def test_transaction_delete_view_post(self):
        url = reverse('transaction_delete', kwargs={'pk': self.transaction.pk})
        response = self.client.post(url)
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Transaction.objects.filter(pk=self.transaction.pk).exists())
        
        # Check ActivityLog
        self.assertTrue(ActivityLog.objects.filter(
            user=self.user, 
            action="Deleted Transaction"
        ).exists())

    def test_access_other_user_transaction_edit(self):
        other_cat = Category.objects.get(user=self.other_user, name='Food')
        other_transaction = Transaction.objects.create(
            user=self.other_user,
            category=other_cat,
            amount=Decimal('100.00'),
            type='EXPENSE',
            date=timezone.now().date(),
            description='Other User Transaction'
        )
        url = reverse('transaction_edit', kwargs={'pk': other_transaction.pk})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 404)

class CategoryViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='password123')
        self.client = Client()
        self.client.login(username='testuser', password='password123')

    def test_category_list_view(self):
        response = self.client.get(reverse('category_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Salary') # Default category

    def test_category_create_view_post(self):
        data = {
            'name': 'Gifts',
            'type': 'INCOME',
            'icon': 'redeem'
        }
        response = self.client.post(reverse('category_create'), data)
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Category.objects.filter(name='Gifts', user=self.user).exists())

    def test_category_delete_with_transactions(self):
        # Create a category and a transaction for it
        cat = Category.objects.create(name='Temp', type='EXPENSE', user=self.user)
        Transaction.objects.create(
            user=self.user, category=cat, amount=Decimal('10.00'), 
            type='EXPENSE', date=timezone.now().date()
        )
        
        url = reverse('category_delete', kwargs={'pk': cat.pk})
        response = self.client.post(url)
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Category.objects.filter(pk=cat.pk).exists()) # Should still exist
        
        # Check for error message in session
        from django.contrib.messages import get_messages
        messages = list(get_messages(response.wsgi_request))
        self.assertTrue(any("Cannot delete category with existing transactions" in str(m) for m in messages))
