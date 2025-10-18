import uuid
from django.db import models


class SwapRequest(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('accepted', 'Accepted'),
        ('rejected', 'Rejected'),
        ('expired', 'Expired'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    slot = models.ForeignKey('scheduling.Slot', on_delete=models.CASCADE, related_name='swap_requests')
    requester = models.ForeignKey('teams.Member', on_delete=models.CASCADE, related_name='swap_requests')
    target = models.ForeignKey('teams.Member', on_delete=models.CASCADE, related_name='swap_responses')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    resolved_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Swap: {self.requester.user.name} <-> {self.target.user.name} ({self.status})"
