from rest_framework import serializers
from .models import Slot, Assignment


class SlotSerializer(serializers.ModelSerializer):
    """
    Serializer for displaying slot and its assignment.
    """
    team_name = serializers.CharField(source='team.name', read_only=True)
    assignment = serializers.SerializerMethodField()

    class Meta:
        model = Slot
        fields = [
            'id', 'team', 'team_name', 'start', 'end',
            'is_holiday', 'index', 'assignment'
        ]
        read_only_fields = ['id', 'team', 'team_name', 'assignment']

    def get_assignment(self, obj):
        if hasattr(obj, 'assignment') and obj.assignment:
            return {
                'id': obj.assignment.id,
                'member_name': obj.assignment.member.user.name,
                'member_id': obj.assignment.member.id,
                'status': obj.assignment.status
            }
        return None


class AssignmentSerializer(serializers.ModelSerializer):
    """
    Serializer for showing assignment details.
    """
    member_name = serializers.CharField(source='member.user.name', read_only=True)
    slot_date = serializers.DateField(source='slot.start', read_only=True)

    class Meta:
        model = Assignment
        fields = [
            'id', 'slot', 'member', 'member_name',
            'slot_date', 'status', 'created_at'
        ]
        read_only_fields = ['id', 'created_at', 'member_name', 'slot_date']


class MonthlySlotGenerationSerializer(serializers.Serializer):
    """
    Serializer for validating monthly slot generation requests.
    """
    year = serializers.IntegerField()
    month = serializers.IntegerField()

    def validate_month(self, value):
        if not 1 <= value <= 12:
            raise serializers.ValidationError("Month must be between 1 and 12.")
        return value

    def validate_year(self, value):
        if value < 2020 or value > 2035:
            raise serializers.ValidationError("Year must be between 2020 and 2035.")
        return value
