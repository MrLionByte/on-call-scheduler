from rest_framework import serializers
from .models import SwapRequest
from hirethon_template.scheduling.models import Slot
from hirethon_template.teams.models import Member


class SwapRequestSerializer(serializers.ModelSerializer):
    """Full swap request serializer for detailed views"""
    requester_name = serializers.CharField(source='requester.user.name', read_only=True)
    requester_email = serializers.CharField(source='requester.user.email', read_only=True)
    target_name = serializers.CharField(source='target.user.name', read_only=True)
    target_email = serializers.CharField(source='target.user.email', read_only=True)
    slot_date = serializers.DateField(source='slot.start', read_only=True)
    slot_is_holiday = serializers.BooleanField(source='slot.is_holiday', read_only=True)
    team_name = serializers.CharField(source='slot.team.name', read_only=True)
    
    class Meta:
        model = SwapRequest
        fields = [
            'id', 'slot', 'requester', 'target', 'status', 
            'requester_name', 'requester_email', 'target_name', 'target_email',
            'slot_date', 'slot_is_holiday', 'team_name', 'created_at', 'resolved_at'
        ]
        read_only_fields = ['id', 'created_at', 'resolved_at']


class SwapRequestCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating swap requests - team member focused"""
    class Meta:
        model = SwapRequest
        fields = ['slot', 'target']
    
    def validate(self, data):
        slot = data['slot']
        target = data['target']
        requester = self.context['requester']
        
        # Check if requester is assigned to the slot
        if not hasattr(slot, 'assignment') or slot.assignment.member != requester:
            raise serializers.ValidationError("You are not assigned to this slot.")
        
        # Check if target is a member of the same team
        if target.team != slot.team:
            raise serializers.ValidationError("Target member must be from the same team.")
        
        # Check if target is not the same as requester
        if target == requester:
            raise serializers.ValidationError("Cannot swap with yourself.")
        
        # Check if there's already a pending swap for this slot
        existing_swap = SwapRequest.objects.filter(
            slot=slot,
            status='pending'
        ).exists()
        
        if existing_swap:
            raise serializers.ValidationError("There is already a pending swap request for this slot.")
        
        # Check if target has conflicting assignments
        if self._has_conflicting_assignments(target, slot):
            raise serializers.ValidationError("Target member has conflicting assignments.")
        
        return data
    
    def _has_conflicting_assignments(self, target, slot):
        """Check if target has assignments that conflict with the swap slot."""
        from hirethon_template.scheduling.models import Assignment
        from datetime import timedelta
        
        # Check for assignments on the same day
        same_day_assignments = Assignment.objects.filter(
            member=target,
            slot__start__date=slot.start,
            status__in=['assigned', 'pending_swap']
        ).exists()
        
        if same_day_assignments:
            return True
        
        # Check for rest gap violations
        if target.rest_gap_hours > 0:
            gap_start = slot.start - timedelta(hours=target.rest_gap_hours)
            gap_end = slot.start + timedelta(hours=target.rest_gap_hours)
            
            recent_assignments = Assignment.objects.filter(
                member=target,
                slot__start__gte=gap_start,
                slot__start__lte=gap_end,
                status__in=['assigned', 'pending_swap']
            ).exists()
            
            if recent_assignments:
                return True
        
        return False


class SwapRequestListSerializer(serializers.ModelSerializer):
    """Optimized serializer for listing swap requests - React frontend friendly"""
    requester_name = serializers.CharField(source='requester.user.name', read_only=True)
    target_name = serializers.CharField(source='target.user.name', read_only=True)
    slot_date = serializers.DateField(source='slot.start', read_only=True)
    slot_is_holiday = serializers.BooleanField(source='slot.is_holiday', read_only=True)
    team_name = serializers.CharField(source='slot.team.name', read_only=True)
    can_respond = serializers.SerializerMethodField()
    
    class Meta:
        model = SwapRequest
        fields = [
            'id', 'slot', 'requester_name', 'target_name', 'status',
            'slot_date', 'slot_is_holiday', 'team_name', 'can_respond', 
            'created_at', 'resolved_at'
        ]
    
    def get_can_respond(self, obj):
        """Check if current user can respond to this swap request"""
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            return False
        
        # User can respond if they are the target
        return obj.target.user == request.user


class SwapRequestActionSerializer(serializers.Serializer):
    """Serializer for swap request actions (accept/reject)"""
    action = serializers.ChoiceField(choices=['accept', 'reject'])
    
    def validate_action(self, value):
        if value not in ['accept', 'reject']:
            raise serializers.ValidationError("Action must be 'accept' or 'reject'.")
        return value
