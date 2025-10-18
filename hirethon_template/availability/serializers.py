from rest_framework import serializers
from .models import Availability
from hirethon_template.teams.models import Member


class AvailabilitySerializer(serializers.ModelSerializer):
    member_name = serializers.CharField(source='member.user.name', read_only=True)
    member_email = serializers.CharField(source='member.user.email', read_only=True)
    
    class Meta:
        model = Availability
        fields = [
            'id', 'member', 'member_name', 'member_email', 
            'start', 'end', 'reason', 'hard'
        ]
        read_only_fields = ['id']

    def validate(self, data):
        if data['start'] >= data['end']:
            raise serializers.ValidationError("Start time must be before end time.")
        return data


class AvailabilityCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Availability
        fields = ['member', 'start', 'end', 'reason', 'hard']

    def validate(self, data):
        if data['start'] >= data['end']:
            raise serializers.ValidationError("Start time must be before end time.")
        return data
