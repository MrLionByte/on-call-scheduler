from django.contrib import admin
from .models import SwapRequest


@admin.register(SwapRequest)
class SwapRequestAdmin(admin.ModelAdmin):
    list_display = ['requester', 'target', 'slot', 'status', 'created_at']
    list_filter = ['status', 'created_at', 'slot__team']
    search_fields = ['requester__user__name', 'target__user__name', 'slot__team__name']
    date_hierarchy = 'created_at'
