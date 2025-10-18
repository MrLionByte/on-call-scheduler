import uuid
from django.db import models


class Slot(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    team = models.ForeignKey('teams.Team', on_delete=models.CASCADE, related_name='slots')
    start = models.DateField()
    end = models.DateField()
    is_holiday = models.BooleanField(default=False)
    index = models.IntegerField()  # Day index (1-31)

    class Meta:
        ordering = ['start']

    def __str__(self):
        return f"{self.team.name} - {self.start} (Day {self.index})"


class Assignment(models.Model):
    STATUS_CHOICES = [
        ('assigned', 'Assigned'),
        ('pending_swap', 'Pending Swap'),
        ('forced', 'Forced'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    slot = models.OneToOneField(Slot, on_delete=models.CASCADE, related_name='assignment')
    member = models.ForeignKey('teams.Member', on_delete=models.CASCADE, related_name='assignments')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='assigned')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"{self.member.user.name} assigned to {self.slot.start}"
