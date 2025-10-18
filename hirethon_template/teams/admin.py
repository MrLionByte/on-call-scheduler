from django.contrib import admin
from .models import Team, Member


@admin.register(Team)
class TeamAdmin(admin.ModelAdmin):
    list_display = ['name', 'organization', 'created_at']
    list_filter = ['organization', 'created_at']
    search_fields = ['name', 'organization__name']


@admin.register(Member)
class MemberAdmin(admin.ModelAdmin):
    list_display = ['user', 'team', 'role', 'monthly_cap_days', 'rest_gap_hours']
    list_filter = ['role', 'team__organization', 'team']
    search_fields = ['user__name', 'user__email', 'team__name']
