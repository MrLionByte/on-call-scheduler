import pytest
from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase
from rest_framework import status
from datetime import date, timedelta
from unittest.mock import patch

from .models import SwapRequest
from hirethon_template.teams.models import Team, Member
from hirethon_template.organizations.models import Organization
from hirethon_template.scheduling.models import Slot, Assignment
from hirethon_template.availability.models import Availability

User = get_user_model()


class SwapRequestModelTest(TestCase):
    """Test SwapRequest model functionality"""
    
    def setUp(self):
        self.user1 = User.objects.create_user(
            email='user1@test.com',
            password='testpass123',
            name='User One'
        )
        self.user2 = User.objects.create_user(
            email='user2@test.com',
            password='testpass123',
            name='User Two'
        )
        
        self.org = Organization.objects.create(
            name='Test Org',
            admin=self.user1
        )
        
        self.team = Team.objects.create(
            name='Test Team',
            organization=self.org
        )
        
        self.member1 = Member.objects.create(
            user=self.user1,
            team=self.team,
            role='member'
        )
        
        self.member2 = Member.objects.create(
            user=self.user2,
            team=self.team,
            role='member'
        )
        
        self.slot = Slot.objects.create(
            team=self.team,
            start=date.today(),
            end=date.today(),
            index=1
        )
        
        self.assignment = Assignment.objects.create(
            slot=self.slot,
            member=self.member1,
            status='assigned'
        )
    
    def test_swap_request_creation(self):
        """Test creating a swap request"""
        swap = SwapRequest.objects.create(
            slot=self.slot,
            requester=self.member1,
            target=self.member2,
            status='pending'
        )
        
        self.assertEqual(swap.slot, self.slot)
        self.assertEqual(swap.requester, self.member1)
        self.assertEqual(swap.target, self.member2)
        self.assertEqual(swap.status, 'pending')
        self.assertIsNotNone(swap.created_at)
    
    def test_swap_request_str(self):
        """Test string representation of swap request"""
        swap = SwapRequest.objects.create(
            slot=self.slot,
            requester=self.member1,
            target=self.member2
        )
        
        expected_str = f"Swap: {self.member1.user.name} <-> {self.member2.user.name} (pending)"
        self.assertEqual(str(swap), expected_str)


class SwapRequestAPITest(APITestCase):
    """Test swap request API endpoints"""
    
    def setUp(self):
        self.user1 = User.objects.create_user(
            email='user1@test.com',
            password='testpass123',
            name='User One'
        )
        self.user2 = User.objects.create_user(
            email='user2@test.com',
            password='testpass123',
            name='User Two'
        )
        
        self.org = Organization.objects.create(
            name='Test Org',
            admin=self.user1
        )
        
        self.team = Team.objects.create(
            name='Test Team',
            organization=self.org
        )
        
        self.member1 = Member.objects.create(
            user=self.user1,
            team=self.team,
            role='member'
        )
        
        self.member2 = Member.objects.create(
            user=self.user2,
            team=self.team,
            role='member'
        )
        
        self.slot = Slot.objects.create(
            team=self.team,
            start=date.today(),
            end=date.today(),
            index=1
        )
        
        self.assignment = Assignment.objects.create(
            slot=self.slot,
            member=self.member1,
            status='assigned'
        )
    
    def test_create_swap_request_success(self):
        """Test successful swap request creation"""
        self.client.force_authenticate(user=self.user1)
        
        data = {
            'slot': self.slot.id,
            'target': self.member2.id,
            'team_id': self.team.id
        }
        
        response = self.client.post('/api/swaps/', data)
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(SwapRequest.objects.count(), 1)
        
        swap = SwapRequest.objects.first()
        self.assertEqual(swap.requester, self.member1)
        self.assertEqual(swap.target, self.member2)
        self.assertEqual(swap.status, 'pending')
    
    def test_create_swap_request_not_assigned(self):
        """Test swap request creation when user is not assigned to slot"""
        self.client.force_authenticate(user=self.user2)
        
        data = {
            'slot': self.slot.id,
            'target': self.member1.id,
            'team_id': self.team.id
        }
        
        response = self.client.post('/api/swaps/', data)
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('You are not assigned to this slot', str(response.data))
    
    def test_create_swap_request_self_swap(self):
        """Test swap request creation when trying to swap with self"""
        self.client.force_authenticate(user=self.user1)
        
        data = {
            'slot': self.slot.id,
            'target': self.member1.id,
            'team_id': self.team.id
        }
        
        response = self.client.post('/api/swaps/', data)
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('Cannot swap with yourself', str(response.data))
    
    def test_list_swap_requests(self):
        """Test listing swap requests for team"""
        # Create a swap request
        swap = SwapRequest.objects.create(
            slot=self.slot,
            requester=self.member1,
            target=self.member2
        )
        
        self.client.force_authenticate(user=self.user1)
        response = self.client.get(f'/api/swaps/?team_id={self.team.id}')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['id'], str(swap.id))
    
    def test_accept_swap_request(self):
        """Test accepting a swap request"""
        swap = SwapRequest.objects.create(
            slot=self.slot,
            requester=self.member1,
            target=self.member2
        )
        
        self.client.force_authenticate(user=self.user2)
        response = self.client.post(f'/api/swaps/{swap.id}/accept/')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        swap.refresh_from_db()
        self.assertEqual(swap.status, 'accepted')
        self.assertIsNotNone(swap.resolved_at)
        
        # Check that assignment was transferred
        self.assignment.refresh_from_db()
        self.assertEqual(self.assignment.member, self.member2)
    
    def test_reject_swap_request(self):
        """Test rejecting a swap request"""
        swap = SwapRequest.objects.create(
            slot=self.slot,
            requester=self.member1,
            target=self.member2
        )
        
        self.client.force_authenticate(user=self.user2)
        response = self.client.post(f'/api/swaps/{swap.id}/reject/')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        swap.refresh_from_db()
        self.assertEqual(swap.status, 'rejected')
        self.assertIsNotNone(swap.resolved_at)
    
    def test_accept_swap_unauthorized(self):
        """Test accepting swap request by non-target user"""
        swap = SwapRequest.objects.create(
            slot=self.slot,
            requester=self.member1,
            target=self.member2
        )
        
        # Try to accept as requester (should fail)
        self.client.force_authenticate(user=self.user1)
        response = self.client.post(f'/api/swaps/{swap.id}/accept/')
        
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
    
    def test_swap_request_conflict_validation(self):
        """Test swap request validation with conflicts"""
        # Create conflicting assignment for target
        tomorrow = date.today() + timedelta(days=1)
        conflict_slot = Slot.objects.create(
            team=self.team,
            start=tomorrow,
            end=tomorrow,
            index=2
        )
        
        Assignment.objects.create(
            slot=conflict_slot,
            member=self.member2,
            status='assigned'
        )
        
        # Create availability conflict
        Availability.objects.create(
            member=self.member2,
            start=self.slot.start,
            end=self.slot.end,
            hard=True
        )
        
        self.client.force_authenticate(user=self.user1)
        
        data = {
            'slot': self.slot.id,
            'target': self.member2.id,
            'team_id': self.team.id
        }
        
        response = self.client.post('/api/swaps/', data)
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('conflicting assignments', str(response.data))


class SwapRequestValidationTest(TestCase):
    """Test swap request validation logic"""
    
    def setUp(self):
        self.user1 = User.objects.create_user(
            email='user1@test.com',
            password='testpass123',
            name='User One'
        )
        self.user2 = User.objects.create_user(
            email='user2@test.com',
            password='testpass123',
            name='User Two'
        )
        
        self.org = Organization.objects.create(
            name='Test Org',
            admin=self.user1
        )
        
        self.team = Team.objects.create(
            name='Test Team',
            organization=self.org
        )
        
        self.member1 = Member.objects.create(
            user=self.user1,
            team=self.team,
            role='member'
        )
        
        self.member2 = Member.objects.create(
            user=self.user2,
            team=self.team,
            role='member',
            rest_gap_hours=24
        )
        
        self.slot = Slot.objects.create(
            team=self.team,
            start=date.today(),
            end=date.today(),
            index=1
        )
        
        self.assignment = Assignment.objects.create(
            slot=self.slot,
            member=self.member1,
            status='assigned'
        )
    
    def test_rest_gap_violation(self):
        """Test swap request with rest gap violation"""
        # Create assignment within rest gap
        yesterday = date.today() - timedelta(days=1)
        gap_slot = Slot.objects.create(
            team=self.team,
            start=yesterday,
            end=yesterday,
            index=0
        )
        
        Assignment.objects.create(
            slot=gap_slot,
            member=self.member2,
            status='assigned'
        )
        
        swap = SwapRequest.objects.create(
            slot=self.slot,
            requester=self.member1,
            target=self.member2
        )
        
        # Import the validation function
        from hirethon_template.swaps.views import _validate_swap_eligibility
        
        # Should return False due to rest gap violation
        self.assertFalse(_validate_swap_eligibility(swap))
    
    def test_same_day_conflict(self):
        """Test swap request with same day conflict"""
        # Create assignment on same day
        same_day_slot = Slot.objects.create(
            team=self.team,
            start=self.slot.start,
            end=self.slot.end,
            index=2
        )
        
        Assignment.objects.create(
            slot=same_day_slot,
            member=self.member2,
            status='assigned'
        )
        
        swap = SwapRequest.objects.create(
            slot=self.slot,
            requester=self.member1,
            target=self.member2
        )
        
        from hirethon_template.swaps.views import _validate_swap_eligibility
        
        # Should return False due to same day conflict
        self.assertFalse(_validate_swap_eligibility(swap))


@pytest.mark.django_db
class SwapRequestIntegrationTest(APITestCase):
    """Integration tests for swap request functionality"""
    
    def setUp(self):
        self.user1 = User.objects.create_user(
            email='user1@test.com',
            password='testpass123',
            name='User One'
        )
        self.user2 = User.objects.create_user(
            email='user2@test.com',
            password='testpass123',
            name='User Two'
        )
        
        self.org = Organization.objects.create(
            name='Test Org',
            admin=self.user1
        )
        
        self.team = Team.objects.create(
            name='Test Team',
            organization=self.org
        )
        
        self.member1 = Member.objects.create(
            user=self.user1,
            team=self.team,
            role='member'
        )
        
        self.member2 = Member.objects.create(
            user=self.user2,
            team=self.team,
            role='member'
        )
    
    def test_complete_swap_workflow(self):
        """Test complete swap workflow from creation to acceptance"""
        # Create slot and assignment
        slot = Slot.objects.create(
            team=self.team,
            start=date.today(),
            end=date.today(),
            index=1
        )
        
        assignment = Assignment.objects.create(
            slot=slot,
            member=self.member1,
            status='assigned'
        )
        
        # Step 1: Create swap request
        self.client.force_authenticate(user=self.user1)
        
        data = {
            'slot': slot.id,
            'target': self.member2.id,
            'team_id': self.team.id
        }
        
        response = self.client.post('/api/swaps/', data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        swap = SwapRequest.objects.first()
        self.assertEqual(swap.status, 'pending')
        
        # Step 2: Accept swap request
        self.client.force_authenticate(user=self.user2)
        
        response = self.client.post(f'/api/swaps/{swap.id}/accept/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # Step 3: Verify swap was executed
        swap.refresh_from_db()
        assignment.refresh_from_db()
        
        self.assertEqual(swap.status, 'accepted')
        self.assertEqual(assignment.member, self.member2)
        self.assertEqual(assignment.status, 'assigned')
    
    def test_swap_request_list_filtering(self):
        """Test that swap requests are properly filtered by team membership"""
        # Create another team and member
        other_org = Organization.objects.create(
            name='Other Org',
            admin=self.user2
        )
        
        other_team = Team.objects.create(
            name='Other Team',
            organization=other_org
        )
        
        # Create swap request in other team
        other_slot = Slot.objects.create(
            team=other_team,
            start=date.today(),
            end=date.today(),
            index=1
        )
        
        other_assignment = Assignment.objects.create(
            slot=other_slot,
            member=self.member2,
            status='assigned'
        )
        
        other_swap = SwapRequest.objects.create(
            slot=other_slot,
            requester=self.member2,
            target=self.member1
        )
        
        # Create swap request in user's team
        slot = Slot.objects.create(
            team=self.team,
            start=date.today(),
            end=date.today(),
            index=1
        )
        
        assignment = Assignment.objects.create(
            slot=slot,
            member=self.member1,
            status='assigned'
        )
        
        team_swap = SwapRequest.objects.create(
            slot=slot,
            requester=self.member1,
            target=self.member2
        )
        
        # List swaps for user's team
        self.client.force_authenticate(user=self.user1)
        response = self.client.get(f'/api/swaps/?team_id={self.team.id}')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['id'], str(team_swap.id))