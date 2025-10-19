from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.db import transaction
from django.utils import timezone
from django.db import models
from .models import SwapRequest
from .serializers import (
    SwapRequestSerializer, SwapRequestCreateSerializer, 
    SwapRequestActionSerializer, SwapRequestListSerializer
)
from hirethon_template.scheduling.models import Assignment
from hirethon_template.teams.models import Member


class SwapRequestListCreateView(generics.ListCreateAPIView):
    """
    List and create swap requests for team members.
    GET /api/swaps/?team_id=... - List swaps for team
    POST /api/swaps/ - Create new swap request
    """
    permission_classes = [IsAuthenticated]
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return SwapRequestCreateSerializer
        return SwapRequestListSerializer
    
    def get_queryset(self):
        team_id = self.request.query_params.get('team_id')
        if not team_id:
            return SwapRequest.objects.none()
        
        # Check if user is a member of the team
        try:
            member = Member.objects.get(user=self.request.user, team_id=team_id)
        except Member.DoesNotExist:
            return SwapRequest.objects.none()
        
        # Return swaps where user is either requester or target
        return SwapRequest.objects.filter(
            slot__team_id=team_id
        ).filter(
            models.Q(requester=member) | models.Q(target=member)
        ).order_by('-created_at')
    
    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['request'] = self.request
        return context
    
    def perform_create(self, serializer):
        # Get the requester (current user's member record)
        team_id = self.request.data.get('team_id')
        if not team_id:
            raise serializers.ValidationError("team_id is required.")
        
        try:
            requester = Member.objects.get(user=self.request.user, team_id=team_id)
        except Member.DoesNotExist:
            raise serializers.ValidationError("You are not a member of this team.")
        
        serializer.save(requester=requester)


class SwapRequestDetailView(generics.RetrieveAPIView):
    """
    Retrieve a specific swap request.
    GET /api/swaps/{id}/
    """
    serializer_class = SwapRequestSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        if not self.request.user.is_authenticated:
            return SwapRequest.objects.none()
        
        # Allow access if user is either requester or target
        return SwapRequest.objects.filter(
            models.Q(requester__user=self.request.user) | 
            models.Q(target__user=self.request.user)
        )


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def accept_swap(request, swap_id):
    """
    Accept a swap request.
    POST /api/swaps/{id}/accept/
    """
    swap = get_object_or_404(SwapRequest, id=swap_id)
    
    # Check if user is the target of the swap
    if swap.target.user != request.user:
        return Response(
            {'error': 'Only the target member can accept this swap.'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    # Check if swap is still pending
    if swap.status != 'pending':
        return Response(
            {'error': 'This swap request is no longer pending.'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        with transaction.atomic():
            # Validate the swap is still valid
            if not _validate_swap_eligibility(swap):
                return Response(
                    {'error': 'Swap is no longer valid due to conflicts.'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Perform the swap
            _execute_swap(swap)
            
            # Update swap status
            swap.status = 'accepted'
            swap.resolved_at = timezone.now()
            swap.save()
            
            return Response({
                'message': 'Swap accepted successfully',
                'swap': SwapRequestSerializer(swap, context={'request': request}).data
            }, status=status.HTTP_200_OK)
            
    except Exception as e:
        return Response(
            {'error': f'Failed to accept swap: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def reject_swap(request, swap_id):
    """
    Reject a swap request.
    POST /api/swaps/{id}/reject/
    """
    swap = get_object_or_404(SwapRequest, id=swap_id)
    
    # Check if user is the target of the swap
    if swap.target.user != request.user:
        return Response(
            {'error': 'Only the target member can reject this swap.'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    # Check if swap is still pending
    if swap.status != 'pending':
        return Response(
            {'error': 'This swap request is no longer pending.'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Update swap status
    swap.status = 'rejected'
    swap.resolved_at = timezone.now()
    swap.save()
    
    return Response({
        'message': 'Swap rejected',
        'swap': SwapRequestSerializer(swap, context={'request': request}).data
    }, status=status.HTTP_200_OK)


def _validate_swap_eligibility(swap):
    """Validate that the swap is still eligible to be executed."""
    from datetime import timedelta
    
    # Check if requester is still assigned to the slot
    if not hasattr(swap.slot, 'assignment') or swap.slot.assignment.member != swap.requester:
        return False
    
    # Check if target has conflicting assignments
    target = swap.target
    
    # Check for assignments on the same day
    same_day_assignments = Assignment.objects.filter(
        member=target,
        slot__start__date=swap.slot.start,
        status__in=['assigned', 'pending_swap']
    ).exclude(slot=swap.slot).exists()
    
    if same_day_assignments:
        return False
    
    # Check for rest gap violations
    if target.rest_gap_hours > 0:
        gap_start = swap.slot.start - timedelta(hours=target.rest_gap_hours)
        gap_end = swap.slot.start + timedelta(hours=target.rest_gap_hours)
        
        recent_assignments = Assignment.objects.filter(
            member=target,
            slot__start__gte=gap_start,
            slot__start__lte=gap_end,
            status__in=['assigned', 'pending_swap']
        ).exclude(slot=swap.slot).exists()
        
        if recent_assignments:
            return False
    
    return True


def _execute_swap(swap):
    """Execute the swap by reassigning the slot."""
    # Update the assignment to the target member
    assignment = swap.slot.assignment
    assignment.member = swap.target
    assignment.status = 'assigned'
    assignment.save()
