from django.test import TestCase
from django.contrib.auth import get_user_model
from .models import Alert

User = get_user_model()


class AlertModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.alert = Alert.objects.create(
            user=self.user,
            title="Test Alert",
            message="This is a test alert message",
            alert_type='info',
            priority='medium'
        )

    def test_alert_creation(self):
        self.assertEqual(self.alert.title, "Test Alert")
        self.assertEqual(self.alert.user, self.user)
        self.assertEqual(self.alert.alert_type, 'info')
        self.assertEqual(self.alert.priority, 'medium')
        self.assertFalse(self.alert.is_read)
        self.assertTrue(self.alert.created_at)
        self.assertTrue(self.alert.updated_at)

    def test_alert_str(self):
        expected = f"Test Alert - {self.user.username}"
        self.assertEqual(str(self.alert), expected)
