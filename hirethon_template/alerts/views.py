from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.db import models
from hirethon_template.alerts.models import Alert
from .serializers import (
    AlertSerializer, AlertListSerializer, AlertResolveSerializer, AlertSummarySerializer
)
from hirethon_template.teams.models import Member


class AlertListView(generics.ListAPIView):
    """
    List alerts for team members.
    GET /api/alerts/?team_id=...
    """
    serializer_class = AlertListSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        team_id = self.request.query_params.get('team_id')
        if not team_id:
            return Alert.objects.none()
        
        # Check if user is a member of the team
        try:
            Member.objects.get(user=self.request.user, team_id=team_id)
        except Member.DoesNotExist:
            return Alert.objects.none()
        
        # Return unresolved alerts for the team
        return Alert.objects.filter(
            team_id=team_id,
            resolved=False
        ).order_by('-id')
    
    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['request'] = self.request
        return context


class AlertDetailView(generics.RetrieveAPIView):
    """
    Retrieve a specific alert.
    GET /api/alerts/{id}/
    """
    serializer_class = AlertSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        if not self.request.user.is_authenticated:
            return Alert.objects.none()
        
        # Allow access if user is a member of the alert's team
        return Alert.objects.filter(
            team__members__user=self.request.user
        )
    
    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['request'] = self.request
        return context


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def resolve_alert(request, alert_id):
    """
    Mark an alert as resolved (managers only).
    POST /api/alerts/{id}/resolve/
    """
    alert = get_object_or_404(Alert, id=alert_id)
    
    # Check if user is a manager of the team
    if not alert.team.members.filter(
        user=request.user, 
        role__in=['manager', 'admin']
    ).exists():
        return Response(
            {'error': 'Only team managers can resolve alerts.'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    serializer = AlertResolveSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    # Mark alert as resolved
    alert.resolved = True
    alert.save()
    
    return Response({
        'message': 'Alert resolved successfully',
        'alert': AlertSerializer(alert, context={'request': request}).data
    }, status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def team_alerts_summary(request, team_id):
    """
    Get alerts summary for a team.
    GET /api/teams/{team_id}/alerts/summary/
    """
    try:
        member = Member.objects.get(user=request.user, team_id=team_id)
    except Member.DoesNotExist:
        return Response(
            {'error': 'You are not a member of this team.'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    # Get alert counts
    unresolved_count = Alert.objects.filter(
        team_id=team_id,
        resolved=False
    ).count()
    
    total_count = Alert.objects.filter(team_id=team_id).count()
    resolved_count = total_count - unresolved_count
    
    # Get priority breakdown
    alerts = Alert.objects.filter(team_id=team_id, resolved=False)
    high_priority = sum(1 for alert in alerts if 'unfilled' in alert.message.lower() or 'no eligible' in alert.message.lower())
    medium_priority = sum(1 for alert in alerts if 'conflict' in alert.message.lower() or 'overlap' in alert.message.lower())
    low_priority = unresolved_count - high_priority - medium_priority
    
    team = member.team
    summary_data = {
        'team_id': str(team.id),
        'team_name': team.name,
        'unresolved_alerts': unresolved_count,
        'total_alerts': total_count,
        'resolved_alerts': resolved_count,
        'high_priority_count': high_priority,
        'medium_priority_count': medium_priority,
        'low_priority_count': low_priority
    }
    
    serializer = AlertSummarySerializer(summary_data)
    return Response(serializer.data)
