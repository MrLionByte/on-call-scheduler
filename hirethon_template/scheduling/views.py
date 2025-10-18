from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.db import transaction
from django.utils import timezone
from datetime import datetime, date, timedelta
import calendar
from .models import Slot, Assignment
from .serializers import SlotSerializer, AssignmentSerializer, MonthlySlotGenerationSerializer
from hirethon_template.teams.models import Team, Member


class SlotListView(generics.ListAPIView):
    """
    List all slots for a team.
    GET /api/teams/{team_id}/slots/
    """
    serializer_class = SlotSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        team_id = self.kwargs['team_id']
        team = get_object_or_404(Team, id=team_id)
        
        # Check if user has access to this team
        if not team.members.filter(user=self.request.user).exists():
            return Slot.objects.none()
        
        return Slot.objects.filter(team=team).order_by('start')


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def generate_monthly_slots(request, team_id):
    """
    Generate monthly slots for a team.
    POST /api/teams/{team_id}/slots/generate-month/
    """
    team = get_object_or_404(Team, id=team_id)
    
    # Check if user is a member of the team
    if not team.members.filter(user=request.user).exists():
        return Response(
            {'error': 'You are not a member of this team.'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    serializer = MonthlySlotGenerationSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    year = serializer.validated_data['year']
    month = serializer.validated_data['month']
    
    # Check if slots already exist for this month
    existing_slots = Slot.objects.filter(
        team=team,
        start__year=year,
        start__month=month
    ).exists()
    
    if existing_slots:
        return Response(
            {'error': 'Slots for this month already exist.'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        with transaction.atomic():
            # Generate slots for the month
            slots_created = []
            days_in_month = calendar.monthrange(year, month)[1]
            
            for day in range(1, days_in_month + 1):
                slot_date = date(year, month, day)
                
                # Check if it's a holiday (weekend for now, can be extended)
                is_holiday = slot_date.weekday() >= 5  # Saturday = 5, Sunday = 6
                
                slot = Slot.objects.create(
                    team=team,
                    start=slot_date,
                    end=slot_date,
                    is_holiday=is_holiday,
                    index=day
                )
                slots_created.append(slot)
            
            # Serialize the created slots
            slot_serializer = SlotSerializer(slots_created, many=True)
            
            return Response({
                'message': f'Successfully generated {len(slots_created)} slots for {year}-{month:02d}',
                'slots': slot_serializer.data
            }, status=status.HTTP_201_CREATED)
            
    except Exception as e:
        return Response(
            {'error': f'Failed to generate slots: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def team_coverage_view(request, team_id):
    """
    Get coverage view for a team (green/red status for each day).
    GET /api/teams/{team_id}/coverage/
    """
    team = get_object_or_404(Team, id=team_id)
    
    # Check if user is a member of the team
    if not team.members.filter(user=request.user).exists():
        return Response(
            {'error': 'You are not a member of this team.'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    # Get year and month from query parameters
    year = request.GET.get('year', timezone.now().year)
    month = request.GET.get('month', timezone.now().month)
    
    try:
        year = int(year)
        month = int(month)
    except (ValueError, TypeError):
        return Response(
            {'error': 'Invalid year or month parameter.'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Get slots for the specified month
    slots = Slot.objects.filter(
        team=team,
        start__year=year,
        start__month=month
    ).order_by('start')
    
    coverage_data = []
    for slot in slots:
        has_assignment = hasattr(slot, 'assignment') and slot.assignment is not None
        coverage_data.append({
            'date': slot.start,
            'day_index': slot.index,
            'is_holiday': slot.is_holiday,
            'is_covered': has_assignment,
            'assignment': {
                'member_name': slot.assignment.member.user.name if has_assignment else None,
                'status': slot.assignment.status if has_assignment else None
            } if has_assignment else None
        })
    
    return Response({
        'team_id': str(team.id),
        'team_name': team.name,
        'year': year,
        'month': month,
        'coverage': coverage_data
    })


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def autofill_slot(request, slot_id):
    """
    Manager quick assign to a slot.
    POST /api/slots/{slot_id}/autofill/
    """
    slot = get_object_or_404(Slot, id=slot_id)
    
    # Check if user is a manager of the team
    if not slot.team.members.filter(user=request.user, role='manager').exists():
        return Response(
            {'error': 'Only team managers can autofill slots.'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    # Check if slot already has an assignment
    if hasattr(slot, 'assignment') and slot.assignment:
        return Response(
            {'error': 'Slot already has an assignment.'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Get available members (not on hard unavailability)
    available_members = slot.team.members.exclude(
        availability_blocks__start__lte=slot.start,
        availability_blocks__end__gte=slot.end,
        availability_blocks__hard=True
    )
    
    if not available_members.exists():
        return Response(
            {'error': 'No available members for this slot.'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # For now, just assign the first available member
    # In Phase 4, this will use the fairness algorithm
    member = available_members.first()
    
    assignment = Assignment.objects.create(
        slot=slot,
        member=member,
        status='assigned'
    )
    
    serializer = AssignmentSerializer(assignment)
    return Response(serializer.data, status=status.HTTP_201_CREATED)
