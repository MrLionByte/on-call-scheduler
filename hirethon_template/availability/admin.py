from django.contrib import admin
from .models import Availability


@admin.register(Availability)
class AvailabilityAdmin(admin.ModelAdmin):
    list_display = ['member', 'start', 'end', 'hard', 'reason']
    list_filter = ['hard', 'start', 'end']
    search_fields = ['member__user__name', 'member__user__email', 'reason']
    date_hierarchy = 'start'
