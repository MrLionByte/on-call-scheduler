from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


class AnalyticsEvent(models.Model):
    EVENT_TYPE_CHOICES = [
        ('schedule_view', 'Schedule View'),
        ('schedule_create', 'Schedule Create'),
        ('schedule_update', 'Schedule Update'),
        ('schedule_delete', 'Schedule Delete'),
        ('swap_request', 'Swap Request'),
        ('swap_accept', 'Swap Accept'),
        ('swap_reject', 'Swap Reject'),
        ('availability_update', 'Availability Update'),
        ('alert_view', 'Alert View'),
        ('alert_click', 'Alert Click'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    event_type = models.CharField(max_length=50, choices=EVENT_TYPE_CHOICES)
    event_data = models.JSONField(default=dict, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        user_str = self.user.username if self.user else 'Anonymous'
        return f"{self.event_type} - {user_str} ({self.created_at})"


class AnalyticsReport(models.Model):
    REPORT_TYPE_CHOICES = [
        ('daily', 'Daily'),
        ('weekly', 'Weekly'),
        ('monthly', 'Monthly'),
        ('yearly', 'Yearly'),
    ]

    report_type = models.CharField(max_length=20, choices=REPORT_TYPE_CHOICES)
    period_start = models.DateTimeField()
    period_end = models.DateTimeField()
    data = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.report_type} Report ({self.period_start} to {self.period_end})"
