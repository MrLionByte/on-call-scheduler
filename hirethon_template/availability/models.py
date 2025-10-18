import uuid
from django.db import models


class Availability(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    member = models.ForeignKey('teams.Member', on_delete=models.CASCADE, related_name='availability_blocks')
    start = models.DateTimeField()
    end = models.DateTimeField()
    reason = models.TextField(blank=True)
    hard = models.BooleanField(default=False)

    class Meta:
        ordering = ['start']

    def __str__(self):
        return f"{self.member.user.name} - {self.start} to {self.end} ({'Hard' if self.hard else 'Soft'})"
