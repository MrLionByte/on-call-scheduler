from rest_framework import serializers
from .models import Slot, Assignment
from hirethon_template.teams.models import Team, Member


class SlotSerializer(serializers.ModelSerializer):
    team_name = serializers.CharField(source='team.name', read_only=True)
    assignment = serializers.SerializerMethodField()
    
    class Meta:
        model = Slot
        fields = [
            'id', 'team', 'team_name', 'start', 'end', 
            'is_holiday', 'index', 'assignment'
        ]
        read_only_fields = ['id']

    def get_assignment(self, obj):
        if hasattr(obj, 'assignment'):
            return {
                'id': obj.assignment.id,
                'member_id': obj.assignment.member.id,
                'member_name': obj.assignment.member.user.name,
                'status': obj.assignment.status,
                'created_at': obj.assignment.created_at
            }
        return None


class AssignmentSerializer(serializers.ModelSerializer):
    member_name = serializers.CharField(source='member.user.name', read_only=True)
    member_email = serializers.CharField(source='member.user.email', read_only=True)
    slot_date = serializers.DateField(source='slot.start', read_only=True)
    
    class Meta:
        model = Assignment
        fields = [
            'id', 'slot', 'member', 'member_name', 'member_email',
            'slot_date', 'status', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class MonthlySlotGenerationSerializer(serializers.Serializer):
    year = serializers.IntegerField()
    month = serializers.IntegerField()
    team_id = serializers.UUIDField()
    
    def validate_month(self, value):
        if not 1 <= value <= 12:
            raise serializers.ValidationError("Month must be between 1 and 12.")
        return value
    
    def validate_year(self, value):
        if value < 2020 or value > 2030:
            raise serializers.ValidationError("Year must be between 2020 and 2030.")
        return value
