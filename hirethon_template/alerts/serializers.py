from rest_framework import serializers
from .models import Alert
from hirethon_template.scheduling.models import Slot
from hirethon_template.teams.models import Team


class AlertSerializer(serializers.ModelSerializer):
    """Full alert serializer for detailed views"""
    team_name = serializers.CharField(source='team.name', read_only=True)
    slot_date = serializers.DateField(source='slot.start', read_only=True)
    slot_is_holiday = serializers.BooleanField(source='slot.is_holiday', read_only=True)
    can_resolve = serializers.SerializerMethodField()
    
    class Meta:
        model = Alert
        fields = [
            'id', 'team', 'team_name', 'slot', 'slot_date', 'slot_is_holiday',
            'message', 'resolved', 'can_resolve', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']
    
    def get_can_resolve(self, obj):
        """Check if current user can resolve this alert"""
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            return False
        
        # User can resolve if they are a manager of the team
        return obj.team.members.filter(
            user=request.user, 
            role__in=['manager', 'admin']
        ).exists()


class AlertListSerializer(serializers.ModelSerializer):
    """Optimized serializer for listing alerts - React frontend friendly"""
    team_name = serializers.CharField(source='team.name', read_only=True)
    slot_date = serializers.DateField(source='slot.start', read_only=True)
    slot_is_holiday = serializers.BooleanField(source='slot.is_holiday', read_only=True)
    can_resolve = serializers.SerializerMethodField()
    priority = serializers.SerializerMethodField()
    
    class Meta:
        model = Alert
        fields = [
            'id', 'team', 'team_name', 'slot', 'slot_date', 'slot_is_holiday',
            'message', 'resolved', 'can_resolve', 'priority', 'created_at'
        ]
    
    def get_can_resolve(self, obj):
        """Check if current user can resolve this alert"""
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            return False
        
        # User can resolve if they are a manager of the team
        return obj.team.members.filter(
            user=request.user, 
            role__in=['manager', 'admin']
        ).exists()
    
    def get_priority(self, obj):
        """Determine alert priority based on content"""
        message_lower = obj.message.lower()
        if 'unfilled' in message_lower or 'no eligible' in message_lower:
            return 'high'
        elif 'conflict' in message_lower or 'overlap' in message_lower:
            return 'medium'
        else:
            return 'low'


class AlertResolveSerializer(serializers.Serializer):
    """Serializer for resolving alerts"""
    resolved = serializers.BooleanField(default=True)
    
    def validate_resolved(self, value):
        if not value:
            raise serializers.ValidationError("Alert must be marked as resolved.")
        return value


class AlertSummarySerializer(serializers.Serializer):
    """Serializer for alert summary statistics"""
    team_id = serializers.UUIDField()
    team_name = serializers.CharField()
    unresolved_alerts = serializers.IntegerField()
    total_alerts = serializers.IntegerField()
    resolved_alerts = serializers.IntegerField()
    high_priority_count = serializers.IntegerField()
    medium_priority_count = serializers.IntegerField()
    low_priority_count = serializers.IntegerField()
