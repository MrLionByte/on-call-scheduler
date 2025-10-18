from django.contrib import admin
from .models import Organization, OrganizationInvitation


@admin.register(Organization)
class OrganizationAdmin(admin.ModelAdmin):
    list_display = ['name', 'admin', 'created_at']
    list_filter = ['created_at']
    search_fields = ['name', 'admin__name', 'admin__email']


@admin.register(OrganizationInvitation)
class OrganizationInvitationAdmin(admin.ModelAdmin):
    list_display = ['email', 'organization', 'status', 'invited_by', 'created_at', 'expires_at']
    list_filter = ['status', 'created_at', 'expires_at']
    search_fields = ['email', 'organization__name', 'invited_by__name']
    readonly_fields = ['created_at', 'accepted_at']