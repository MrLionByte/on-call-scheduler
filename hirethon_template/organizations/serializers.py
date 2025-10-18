from rest_framework import serializers
from .models import Organization, OrganizationInvitation


class OrganizationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Organization
        fields = ['id', 'name', 'admin', 'created_at']
        read_only_fields = ['id', 'admin', 'created_at']


class OrganizationInvitationSerializer(serializers.ModelSerializer):
    organization_name = serializers.CharField(source='organization.name', read_only=True)
    invited_by_name = serializers.CharField(source='invited_by.name', read_only=True)
    
    class Meta:
        model = OrganizationInvitation
        fields = ['id', 'organization', 'organization_name', 'email', 'invited_by', 
                 'invited_by_name', 'status', 'created_at', 'expires_at', 'accepted_at']
        read_only_fields = ['id', 'invited_by', 'status', 'created_at', 'accepted_at']
