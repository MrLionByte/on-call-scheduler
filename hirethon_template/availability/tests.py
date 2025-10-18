from django.test import TestCase
from django.contrib.auth import get_user_model
from django.utils import timezone
from .models import Availability

User = get_user_model()


class AvailabilityModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.availability = Availability.objects.create(
            user=self.user,
            status='available',
            start_time=timezone.now(),
            end_time=timezone.now(),
            notes='Test availability'
        )

    def test_availability_creation(self):
        self.assertEqual(self.availability.user, self.user)
        self.assertEqual(self.availability.status, 'available')
        self.assertEqual(self.availability.notes, 'Test availability')
        self.assertTrue(self.availability.created_at)
        self.assertTrue(self.availability.updated_at)

    def test_availability_str(self):
        expected = f"{self.user.username} - available ({self.availability.start_time} to {self.availability.end_time})"
        self.assertEqual(str(self.availability), expected)
