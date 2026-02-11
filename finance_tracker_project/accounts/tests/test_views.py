from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model

User = get_user_model()

class AccountViewTests(TestCase):
    def setUp(self):
        self.client = Client()

    def test_register_view_get(self):
        response = self.client.get(reverse('register'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'auth/register.html')

    def test_register_view_post_success(self):
        data = {
            'username': 'newuser',
            'password1': 'StrongPassword123!',
            'password2': 'StrongPassword123!'
        }
        response = self.client.post(reverse('register'), data)
        self.assertEqual(response.status_code, 302) # Redirect to dashboard
        self.assertTrue(User.objects.filter(username='newuser').exists())

    def test_register_view_post_mismatch(self):
        data = {
            'username': 'mismatch',
            'password1': 'StrongPassword123!',
            'password2': 'different'
        }
        response = self.client.post(reverse('register'), data)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "match")
        self.assertFalse(User.objects.filter(username='mismatch').exists())

    def test_login_view_get(self):
        response = self.client.get(reverse('login'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'auth/login.html')

    def test_login_view_post_success(self):
        User.objects.create_user(username='loginuser', password='StrongPassword123!')
        data = {
            'username': 'loginuser',
            'password': 'StrongPassword123!'
        }
        response = self.client.post(reverse('login'), data)
        self.assertEqual(response.status_code, 302) # Redirect to dashboard

    def test_login_view_post_fail(self):
        data = {
            'username': 'wronguser',
            'password': 'wrongpassword'
        }
        response = self.client.post(reverse('login'), data)
        self.assertEqual(response.status_code, 200)
        # LoginView uses various error messages, but we check if it re-renders with some error indication
        self.assertTrue(response.context['form'].errors)

    def test_logout_view(self):
        User.objects.create_user(username='logoutuser', password='StrongPassword123!')
        self.client.login(username='logoutuser', password='StrongPassword123!')
        # The app uses a POST for logout in base.html, let's test POST
        response = self.client.post(reverse('logout'))
        self.assertEqual(response.status_code, 302) # Redirect to login
