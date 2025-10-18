from ast import Import
from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.db import models
from .models import Availability
from .serializers import AvailabilitySerializer, AvailabilityCreateSerializer
from hirethon_template.teams.models import Member


class AvailabilityListCreateView(generics.ListCreateAPIView):
    """
    List and create availability blocks for a specific member.
    GET /api/members/{member_id}/availability/
    POST /api/members/{member_id}/availability/
    """
    permission_classes = [IsAuthenticated]
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return AvailabilityCreateSerializer
        return AvailabilitySerializer
    
    def get_queryset(self):
        member_id = self.kwargs['member_id']
        member = get_object_or_404(Member, id=member_id)
        
        # Check if user has access to this member's data
        if not self.request.user.is_authenticated:
            return Availability.objects.none()
        
        # Allow if user is the member or is a manager of the team
        if (member.user == self.request.user or 
            member.team.members.filter(user=self.request.user, role='manager').exists()):
            return Availability.objects.filter(member=member).order_by('start')
        
        return Availability.objects.none()
    
    def perform_create(self, serializer):
        member_id = self.kwargs['member_id']
        member = get_object_or_404(Member, id=member_id)
        
        # Check permissions
        if (member.user != self.request.user and 
            not member.team.members.filter(user=self.request.user, role='manager').exists()):
            raise PermissionError("You don't have permission to create availability for this member.")
        
        serializer.save(member=member)


class AvailabilityDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    Retrieve, update or delete a specific availability block.
    GET /api/availability/{id}/
    PUT /api/availability/{id}/
    DELETE /api/availability/{id}/
    """
    serializer_class = AvailabilitySerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        if not self.request.user.is_authenticated:
            return Availability.objects.none()
        
        # Allow access if user is the member or is a manager of the team
        return Availability.objects.filter(
            models.Q(member__user=self.request.user) |
            models.Q(member__team__members__user=self.request.user, 
                    member__team__members__role='manager')
        ).distinct()


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def member_availability_list(request, member_id):
    """
    Get all availability blocks for a specific member.
    GET /api/members/{member_id}/availability/
    """
    member = get_object_or_404(Member, id=member_id)
    
    # Check permissions
    if (member.user != request.user and 
        not member.team.members.filter(user=request.user, role='manager').exists()):
        return Response(
            {'error': 'You don\'t have permission to view this member\'s availability.'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    availabilities = Availability.objects.filter(member=member).order_by('start')
    serializer = AvailabilitySerializer(availabilities, many=True)
    return Response(serializer.data)
