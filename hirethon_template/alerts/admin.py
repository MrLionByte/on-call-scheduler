from django.contrib import admin
from .models import Alert


@admin.register(Alert)
class AlertAdmin(admin.ModelAdmin):
    list_display = ['team', 'slot', 'message', 'resolved', 'id']
    list_filter = ['resolved', 'team']
    search_fields = ['team__name', 'message']
    readonly_fields = ['id']
