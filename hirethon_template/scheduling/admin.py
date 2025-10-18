from django.contrib import admin
from .models import Slot, Assignment


@admin.register(Slot)
class SlotAdmin(admin.ModelAdmin):
    list_display = ['team', 'start', 'end', 'is_holiday', 'index']
    list_filter = ['team', 'is_holiday', 'start']
    search_fields = ['team__name', 'team__organization__name']
    date_hierarchy = 'start'


@admin.register(Assignment)
class AssignmentAdmin(admin.ModelAdmin):
    list_display = ['member', 'slot', 'status', 'created_at']
    list_filter = ['status', 'created_at', 'slot__team']
    search_fields = ['member__user__name', 'member__user__email', 'slot__team__name']
    date_hierarchy = 'created_at'
