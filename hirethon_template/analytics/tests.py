from django.test import TestCase
from django.contrib.auth import get_user_model
from .models import AnalyticsEvent, AnalyticsReport

User = get_user_model()


class AnalyticsEventModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.event = AnalyticsEvent.objects.create(
            user=self.user,
            event_type='schedule_view',
            event_data={'schedule_id': 123},
            ip_address='127.0.0.1'
        )

    def test_analytics_event_creation(self):
        self.assertEqual(self.event.user, self.user)
        self.assertEqual(self.event.event_type, 'schedule_view')
        self.assertEqual(self.event.event_data, {'schedule_id': 123})
        self.assertEqual(self.event.ip_address, '127.0.0.1')
        self.assertTrue(self.event.created_at)

    def test_analytics_event_str(self):
        expected = f"schedule_view - {self.user.username} ({self.event.created_at})"
        self.assertEqual(str(self.event), expected)


class AnalyticsReportModelTest(TestCase):
    def setUp(self):
        from django.utils import timezone
        self.report = AnalyticsReport.objects.create(
            report_type='daily',
            period_start=timezone.now(),
            period_end=timezone.now(),
            data={'total_events': 100}
        )

    def test_analytics_report_creation(self):
        self.assertEqual(self.report.report_type, 'daily')
        self.assertEqual(self.report.data, {'total_events': 100})
        self.assertTrue(self.report.created_at)

    def test_analytics_report_str(self):
        expected = f"daily Report ({self.report.period_start} to {self.report.period_end})"
        self.assertEqual(str(self.report), expected)
