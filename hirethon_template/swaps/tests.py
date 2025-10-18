from django.test import TestCase
from django.contrib.auth import get_user_model
from django.utils import timezone
from .models import Swap

User = get_user_model()


class SwapModelTest(TestCase):
    def setUp(self):
        self.requester = User.objects.create_user(
            username='requester',
            email='requester@example.com',
            password='testpass123'
        )
        self.responder = User.objects.create_user(
            username='responder',
            email='responder@example.com',
            password='testpass123'
        )
        # Note: In a real test, you'd need to create Schedule objects
        # For now, we'll test the basic structure
        self.swap = Swap.objects.create(
            requester=self.requester,
            responder=self.responder,
            status='pending',
            reason='Test swap request'
        )

    def test_swap_creation(self):
        self.assertEqual(self.swap.requester, self.requester)
        self.assertEqual(self.swap.responder, self.responder)
        self.assertEqual(self.swap.status, 'pending')
        self.assertEqual(self.swap.reason, 'Test swap request')
        self.assertTrue(self.swap.created_at)
        self.assertTrue(self.swap.updated_at)

    def test_swap_str(self):
        expected = f"Swap: {self.requester.username} <-> {self.responder.username} (pending)"
        self.assertEqual(str(self.swap), expected)
