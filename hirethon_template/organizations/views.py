from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import timedelta
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.decorators import api_view, permission_classes
from django.db import transaction
from django.db.models import Q

from .models import Organization, OrganizationInvitation
from .serializers import OrganizationSerializer, OrganizationInvitationSerializer

User = get_user_model()


class OrganizationListCreateView(generics.ListCreateAPIView):
    serializer_class = OrganizationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        # Users can only see organizations they own or are invited to
        return Organization.objects.filter(
            Q(admin=self.request.user) | 
            Q(invitations__email=self.request.user.email, invitations__status='accepted')
        ).distinct()

    def perform_create(self, serializer):
        # Only admins can create organizations
        if self.request.user.role != 'admin':
            raise PermissionError("Only admins can create organizations")
        serializer.save(admin=self.request.user)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def invite_member(request, org_id):
    """Invite a member to join an organization"""
    organization = get_object_or_404(Organization, id=org_id)
    
    # Check if user is admin of this organization
    if organization.admin != request.user:
        return Response({'error': 'Only organization admin can invite members'}, 
                       status=status.HTTP_403_FORBIDDEN)
    
    email = request.data.get('email')
    if not email:
        return Response({'error': 'Email is required'}, status=status.HTTP_400_BAD_REQUEST)
    
    # Check if user already exists and is already a member
    try:
        user = User.objects.get(email=email)
        if user.role == 'admin':
            return Response({'error': 'Cannot invite another admin'}, 
                          status=status.HTTP_400_BAD_REQUEST)
    except User.DoesNotExist:
        pass  # User doesn't exist yet, which is fine for invitations
    
    # Create or update invitation
    invitation, created = OrganizationInvitation.objects.get_or_create(
        organization=organization,
        email=email,
        defaults={
            'invited_by': request.user,
            'expires_at': timezone.now() + timedelta(days=7)
        }
    )
    
    if not created and invitation.status == 'pending':
        return Response({'error': 'Invitation already sent'}, status=status.HTTP_400_BAD_REQUEST)
    
    # TODO: Send email notification here
    
    return Response({
        'message': 'Invitation sent successfully',
        'invitation_id': str(invitation.id)
    }, status=status.HTTP_201_CREATED)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def accept_invitation(request, invitation_id):
    """Accept an organization invitation"""
    invitation = get_object_or_404(OrganizationInvitation, id=invitation_id)
    
    # Check if invitation is for this user's email
    if invitation.email != request.user.email:
        return Response({'error': 'This invitation is not for you'}, 
                       status=status.HTTP_403_FORBIDDEN)
    
    # Check if invitation is still valid
    if invitation.status != 'pending':
        return Response({'error': 'Invitation is no longer valid'}, 
                       status=status.HTTP_400_BAD_REQUEST)
    
    if invitation.expires_at < timezone.now():
        invitation.status = 'expired'
        invitation.save()
        return Response({'error': 'Invitation has expired'}, 
                       status=status.HTTP_400_BAD_REQUEST)
    
    # Accept invitation
    with transaction.atomic():
        invitation.status = 'accepted'
        invitation.accepted_at = timezone.now()
        invitation.save()
        
        # Add user to the default team of the organization
        from hirethon_template.teams.models import Team, Member
        default_team = Team.objects.filter(organization=invitation.organization).first()
        if default_team:
            Member.objects.get_or_create(
                user=request.user,
                team=default_team,
                defaults={'role': 'member'}
            )
    
    return Response({'message': 'Invitation accepted successfully'}, 
                   status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def my_invitations(request):
    """Get pending invitations for the current user"""
    invitations = OrganizationInvitation.objects.filter(
        email=request.user.email,
        status='pending',
        expires_at__gt=timezone.now()
    )
    
    serializer = OrganizationInvitationSerializer(invitations, many=True)
    return Response(serializer.data)
