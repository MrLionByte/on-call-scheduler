from django.test import TestCase
from django.contrib.auth import get_user_model
from django.utils import timezone
from .models import Schedule

User = get_user_model()


class ScheduleModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.schedule = Schedule.objects.create(
            user=self.user,
            title="Test Schedule",
            description="A test schedule",
            start_time=timezone.now(),
            end_time=timezone.now()
        )

    def test_schedule_creation(self):
        self.assertEqual(self.schedule.title, "Test Schedule")
        self.assertEqual(self.schedule.user, self.user)
        self.assertTrue(self.schedule.created_at)
        self.assertTrue(self.schedule.updated_at)

    def test_schedule_str(self):
        expected = f"Test Schedule - {self.user.username}"
        self.assertEqual(str(self.schedule), expected)
