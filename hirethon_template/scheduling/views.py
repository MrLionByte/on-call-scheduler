from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.db import transaction
from django.utils import timezone
from datetime import date
import calendar
from .models import Slot, Assignment
from .serializers import SlotSerializer, AssignmentSerializer, MonthlySlotGenerationSerializer
from .services import GreedyFairnessSchedulerService
from hirethon_template.teams.models import Team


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

    if not team.members.filter(user=request.user).exists():
        return Response({'error': 'Not authorized for this team.'}, status=status.HTTP_403_FORBIDDEN)
    
    serializer = MonthlySlotGenerationSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    year = serializer.validated_data['year']
    month = serializer.validated_data['month']
    
    if Slot.objects.filter(team=team, start__year=year, start__month=month).exists():
        return Response({'error': 'Slots for this month already exist.'}, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        with transaction.atomic():
            days_in_month = calendar.monthrange(year, month)[1]
            slots_created = []
            for day in range(1, days_in_month + 1):
                slot_date = date(year, month, day)
                is_holiday = slot_date.weekday() >= 5
                slot = Slot.objects.create(
                    team=team,
                    start=slot_date,
                    end=slot_date,
                    is_holiday=is_holiday,
                    index=day
                )
                slots_created.append(slot)
            
            serializer = SlotSerializer(slots_created, many=True)
            return Response({
                'message': f'{len(slots_created)} slots created for {year}-{month:02d}',
                'slots': serializer.data
            }, status=status.HTTP_201_CREATED)
    
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def team_coverage_view(request, team_id):
    """
    Display coverage for the team (green/red).
    GET /api/teams/{team_id}/coverage/
    """
    team = get_object_or_404(Team, id=team_id)
    
    if not team.members.filter(user=request.user).exists():
        return Response({'error': 'Not authorized.'}, status=status.HTTP_403_FORBIDDEN)
    
    year = int(request.GET.get('year', timezone.now().year))
    month = int(request.GET.get('month', timezone.now().month))
    
    slots = Slot.objects.filter(team=team, start__year=year, start__month=month).order_by('start')
    data = []
    for slot in slots:
        assigned = hasattr(slot, 'assignment') and slot.assignment
        data.append({
            'date': slot.start,
            'day_index': slot.index,
            'is_holiday': slot.is_holiday,
            'is_covered': assigned,
            'member': slot.assignment.member.user.name if assigned else None
        })
    
    return Response({
        'team_id': str(team.id),
        'team_name': team.name,
        'year': year,
        'month': month,
        'coverage': data
    })


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def auto_roster_team(request, team_id):
    """
    Generate greedy fairness auto-roster for a team.
    POST /api/teams/{team_id}/roster/auto/
    """
    team = get_object_or_404(Team, id=team_id)
    
    if not team.members.filter(user=request.user, role='admin').exists():
        return Response({'error': 'Only Admin can run auto-roster.'}, status=status.HTTP_403_FORBIDDEN)
    
    serializer = MonthlySlotGenerationSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    year = serializer.validated_data['year']
    month = serializer.validated_data['month']
    
    if not Slot.objects.filter(team=team, start__year=year, start__month=month).exists():
        return Response({'error': 'No slots found. Generate slots first.'}, status=status.HTTP_400_BAD_REQUEST)
    
    scheduler = GreedyFairnessSchedulerService()
    result = scheduler.generate_greedy_fairness_roster(str(team.id), year, month)
    
    if result['success']:
        return Response({
            'message': f'Fair roster generated for {year}-{month:02d}',
            'assignments_created': result['assignments_created'],
            'alerts_created': result['alerts_created'],
        }, status=status.HTTP_201_CREATED)
    
    return Response({'error': result['error']}, status=status.HTTP_400_BAD_REQUEST)
