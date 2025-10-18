import uuid
from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


class Team(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization = models.ForeignKey('organizations.Organization', on_delete=models.CASCADE, related_name='teams')
    name = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.organization.name})"


class Member(models.Model):
    ROLE_CHOICES = [
        ('member', 'Member'),
        ('manager', 'Manager'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='memberships')
    team = models.ForeignKey(Team, on_delete=models.CASCADE, related_name='members')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='member')
    monthly_cap_days = models.IntegerField(default=0)  # 0 means auto-balanced
    rest_gap_hours = models.IntegerField(default=24)
    skills = models.JSONField(default=dict, blank=True)

    class Meta:
        unique_together = ['user', 'team']

    def __str__(self):
        return f"{self.user.name} - {self.team.name} ({self.role})"
    
    @property
    def assigned_days_count(self):
        """Count the number of assigned days for this member in the current month."""
        from django.utils import timezone
        from scheduling.models import Assignment
        
        now = timezone.now()
        return Assignment.objects.filter(
            member=self,
            slot__start__year=now.year,
            slot__start__month=now.month,
            status__in=['assigned', 'pending_swap']
        ).count()
    
    def get_assigned_days_count_for_month(self, year, month):
        """Count assigned days for a specific month."""
        from scheduling.models import Assignment
        
        return Assignment.objects.filter(
            member=self,
            slot__start__year=year,
            slot__start__month=month,
            status__in=['assigned', 'pending_swap']
        ).count()