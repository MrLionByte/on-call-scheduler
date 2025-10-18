import uuid
from django.db import models


class Alert(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    team = models.ForeignKey('teams.Team', on_delete=models.CASCADE, related_name='alerts')
    slot = models.ForeignKey('scheduling.Slot', on_delete=models.CASCADE, related_name='alerts', null=True, blank=True)
    message = models.TextField()
    resolved = models.BooleanField(default=False)

    class Meta:
        ordering = ['-id']

    def __str__(self):
        return f"{self.team.name} - {self.message[:50]}..."
