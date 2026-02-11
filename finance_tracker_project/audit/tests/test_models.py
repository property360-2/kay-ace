from django.test import TestCase
from django.contrib.auth import get_user_model
from audit.models import ActivityLog

User = get_user_model()

class ActivityLogModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='audituser', password='StrongPassword123!')

    def test_activity_log_creation(self):
        log = ActivityLog.objects.create(
            user=self.user,
            action="Test Action",
            details="Some details about the action"
        )
        self.assertEqual(log.user, self.user)
        self.assertEqual(log.action, "Test Action")
        self.assertEqual(log.details, "Some details about the action")
        self.assertTrue(log.timestamp)

    def test_activity_log_str(self):
        log = ActivityLog.objects.create(
            user=self.user,
            action="Created Transaction"
        )
        expected_str = f"{self.user.username} - Created Transaction at {log.timestamp}"
        self.assertEqual(str(log), expected_str)
