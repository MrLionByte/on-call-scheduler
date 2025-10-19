import pytest
from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase
from rest_framework import status
from datetime import date, timedelta

from .models import Alert
from hirethon_template.teams.models import Team, Member
from hirethon_template.organizations.models import Organization
from hirethon_template.scheduling.models import Slot

User = get_user_model()


class AlertModelTest(TestCase):
    """Test Alert model functionality"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            email='user@test.com',
            password='testpass123',
            name='Test User'
        )
        
        self.org = Organization.objects.create(
            name='Test Org',
            admin=self.user
        )
        
        self.team = Team.objects.create(
            name='Test Team',
            organization=self.org
        )
        
        self.member = Member.objects.create(
            user=self.user,
            team=self.team,
            role='member'
        )
        
        self.slot = Slot.objects.create(
            team=self.team,
            start=date.today(),
            end=date.today(),
            index=1
        )
    
    def test_alert_creation(self):
        """Test creating an alert"""
        alert = Alert.objects.create(
            team=self.team,
            slot=self.slot,
            message='Test alert message',
            resolved=False
        )
        
        self.assertEqual(alert.team, self.team)
        self.assertEqual(alert.slot, self.slot)
        self.assertEqual(alert.message, 'Test alert message')
        self.assertFalse(alert.resolved)
    
    def test_alert_str(self):
        """Test string representation of alert"""
        alert = Alert.objects.create(
            team=self.team,
            message='Test alert message',
            resolved=False
        )
        
        expected_str = f"{self.team.name} - Test alert message..."
        self.assertEqual(str(alert), expected_str)


class AlertAPITest(APITestCase):
    """Test alert API endpoints"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            email='user@test.com',
            password='testpass123',
            name='Test User'
        )
        
        self.manager = User.objects.create_user(
            email='manager@test.com',
            password='testpass123',
            name='Manager User'
        )
        
        self.org = Organization.objects.create(
            name='Test Org',
            admin=self.user
        )
        
        self.team = Team.objects.create(
            name='Test Team',
            organization=self.org
        )
        
        self.member = Member.objects.create(
            user=self.user,
            team=self.team,
            role='member'
        )
        
        self.manager_member = Member.objects.create(
            user=self.manager,
            team=self.team,
            role='manager'
        )
        
        self.slot = Slot.objects.create(
            team=self.team,
            start=date.today(),
            end=date.today(),
            index=1
        )
        
        self.alert = Alert.objects.create(
            team=self.team,
            slot=self.slot,
            message='Test alert message',
            resolved=False
        )
    
    def test_list_alerts_success(self):
        """Test successful alert listing"""
        self.client.force_authenticate(user=self.user)
        
        response = self.client.get(f'/api/alerts/?team_id={self.team.id}')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['id'], str(self.alert.id))
        self.assertEqual(response.data[0]['message'], 'Test alert message')
        self.assertFalse(response.data[0]['resolved'])
    
    def test_list_alerts_unauthorized(self):
        """Test alert listing with unauthorized user"""
        other_user = User.objects.create_user(
            email='other@test.com',
            password='testpass123',
            name='Other User'
        )
        
        self.client.force_authenticate(user=other_user)
        
        response = self.client.get(f'/api/alerts/?team_id={self.team.id}')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 0)
    
    def test_alert_detail_success(self):
        """Test successful alert detail retrieval"""
        self.client.force_authenticate(user=self.user)
        
        response = self.client.get(f'/api/alerts/{self.alert.id}/')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['id'], str(self.alert.id))
        self.assertEqual(response.data['message'], 'Test alert message')
        self.assertFalse(response.data['resolved'])
    
    def test_resolve_alert_success(self):
        """Test successful alert resolution by manager"""
        self.client.force_authenticate(user=self.manager)
        
        data = {'resolved': True}
        response = self.client.post(f'/api/alerts/{self.alert.id}/resolve/', data)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        self.alert.refresh_from_db()
        self.assertTrue(self.alert.resolved)
    
    def test_resolve_alert_unauthorized(self):
        """Test alert resolution by non-manager"""
        self.client.force_authenticate(user=self.user)
        
        data = {'resolved': True}
        response = self.client.post(f'/api/alerts/{self.alert.id}/resolve/', data)
        
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertIn('Only team managers can resolve alerts', str(response.data))
    
    def test_resolve_alert_invalid_data(self):
        """Test alert resolution with invalid data"""
        self.client.force_authenticate(user=self.manager)
        
        data = {'resolved': False}
        response = self.client.post(f'/api/alerts/{self.alert.id}/resolve/', data)
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('Alert must be marked as resolved', str(response.data))
    
    def test_team_alerts_summary(self):
        """Test team alerts summary"""
        # Create additional alerts
        Alert.objects.create(
            team=self.team,
            message='High priority alert - unfilled slot',
            resolved=False
        )
        
        Alert.objects.create(
            team=self.team,
            message='Medium priority alert - conflict detected',
            resolved=False
        )
        
        Alert.objects.create(
            team=self.team,
            message='Low priority alert - general notification',
            resolved=False
        )
        
        # Create resolved alert
        Alert.objects.create(
            team=self.team,
            message='Resolved alert',
            resolved=True
        )
        
        self.client.force_authenticate(user=self.user)
        response = self.client.get(f'/api/alerts/teams/{self.team.id}/summary/')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['team_id'], str(self.team.id))
        self.assertEqual(response.data['team_name'], 'Test Team')
        self.assertEqual(response.data['unresolved_alerts'], 4)
        self.assertEqual(response.data['total_alerts'], 5)
        self.assertEqual(response.data['resolved_alerts'], 1)
        self.assertEqual(response.data['high_priority_count'], 1)
        self.assertEqual(response.data['medium_priority_count'], 1)
        self.assertEqual(response.data['low_priority_count'], 2)
    
    def test_team_alerts_summary_unauthorized(self):
        """Test team alerts summary with unauthorized user"""
        other_user = User.objects.create_user(
            email='other@test.com',
            password='testpass123',
            name='Other User'
        )
        
        self.client.force_authenticate(user=other_user)
        response = self.client.get(f'/api/alerts/teams/{self.team.id}/summary/')
        
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertIn('You are not a member of this team', str(response.data))


class AlertPriorityTest(TestCase):
    """Test alert priority classification"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            email='user@test.com',
            password='testpass123',
            name='Test User'
        )
        
        self.org = Organization.objects.create(
            name='Test Org',
            admin=self.user
        )
        
        self.team = Team.objects.create(
            name='Test Team',
            organization=self.org
        )
        
        self.member = Member.objects.create(
            user=self.user,
            team=self.team,
            role='member'
        )
    
    def test_high_priority_alert(self):
        """Test high priority alert classification"""
        alert = Alert.objects.create(
            team=self.team,
            message='Unfilled slot for tomorrow',
            resolved=False
        )
        
        from hirethon_template.alerts.serializers import AlertListSerializer
        
        serializer = AlertListSerializer(alert)
        self.assertEqual(serializer.data['priority'], 'high')
    
    def test_medium_priority_alert(self):
        """Test medium priority alert classification"""
        alert = Alert.objects.create(
            team=self.team,
            message='Conflict detected in schedule',
            resolved=False
        )
        
        from hirethon_template.alerts.serializers import AlertListSerializer
        
        serializer = AlertListSerializer(alert)
        self.assertEqual(serializer.data['priority'], 'medium')
    
    def test_low_priority_alert(self):
        """Test low priority alert classification"""
        alert = Alert.objects.create(
            team=self.team,
            message='General notification',
            resolved=False
        )
        
        from hirethon_template.alerts.serializers import AlertListSerializer
        
        serializer = AlertListSerializer(alert)
        self.assertEqual(serializer.data['priority'], 'low')


@pytest.mark.django_db
class AlertIntegrationTest(APITestCase):
    """Integration tests for alert functionality"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            email='user@test.com',
            password='testpass123',
            name='Test User'
        )
        
        self.manager = User.objects.create_user(
            email='manager@test.com',
            password='testpass123',
            name='Manager User'
        )
        
        self.org = Organization.objects.create(
            name='Test Org',
            admin=self.user
        )
        
        self.team = Team.objects.create(
            name='Test Team',
            organization=self.org
        )
        
        self.member = Member.objects.create(
            user=self.user,
            team=self.team,
            role='member'
        )
        
        self.manager_member = Member.objects.create(
            user=self.manager,
            team=self.team,
            role='manager'
        )
    
    def test_alert_lifecycle(self):
        """Test complete alert lifecycle"""
        # Create slot
        slot = Slot.objects.create(
            team=self.team,
            start=date.today(),
            end=date.today(),
            index=1
        )
        
        # Create alert
        alert = Alert.objects.create(
            team=self.team,
            slot=slot,
            message='Test alert message',
            resolved=False
        )
        
        # List alerts as member
        self.client.force_authenticate(user=self.user)
        response = self.client.get(f'/api/alerts/?team_id={self.team.id}')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertFalse(response.data[0]['resolved'])
        self.assertTrue(response.data[0]['can_resolve'])  # Should be False for member
        
        # Resolve alert as manager
        self.client.force_authenticate(user=self.manager)
        
        data = {'resolved': True}
        response = self.client.post(f'/api/alerts/{alert.id}/resolve/', data)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # Verify alert is resolved
        alert.refresh_from_db()
        self.assertTrue(alert.resolved)
        
        # List alerts again - should not show resolved alert
        self.client.force_authenticate(user=self.user)
        response = self.client.get(f'/api/alerts/?team_id={self.team.id}')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 0)
    
    def test_alert_permissions(self):
        """Test alert permissions for different user roles"""
        slot = Slot.objects.create(
            team=self.team,
            start=date.today(),
            end=date.today(),
            index=1
        )
        
        alert = Alert.objects.create(
            team=self.team,
            slot=slot,
            message='Test alert message',
            resolved=False
        )
        
        # Test member permissions
        self.client.force_authenticate(user=self.user)
        response = self.client.get(f'/api/alerts/{alert.id}/')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertFalse(response.data['can_resolve'])
        
        # Test manager permissions
        self.client.force_authenticate(user=self.manager)
        response = self.client.get(f'/api/alerts/{alert.id}/')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['can_resolve'])
    
    def test_alert_summary_calculation(self):
        """Test alert summary calculation with various alert types"""
        # Create different types of alerts
        Alert.objects.create(
            team=self.team,
            message='Unfilled slot for tomorrow',
            resolved=False
        )
        
        Alert.objects.create(
            team=self.team,
            message='Conflict detected in schedule',
            resolved=False
        )
        
        Alert.objects.create(
            team=self.team,
            message='General notification',
            resolved=False
        )
        
        Alert.objects.create(
            team=self.team,
            message='Another unfilled slot',
            resolved=False
        )
        
        Alert.objects.create(
            team=self.team,
            message='Resolved alert',
            resolved=True
        )
        
        self.client.force_authenticate(user=self.user)
        response = self.client.get(f'/api/alerts/teams/{self.team.id}/summary/')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # Verify counts
        self.assertEqual(response.data['unresolved_alerts'], 4)
        self.assertEqual(response.data['total_alerts'], 5)
        self.assertEqual(response.data['resolved_alerts'], 1)
        self.assertEqual(response.data['high_priority_count'], 2)  # 2 unfilled slots
        self.assertEqual(response.data['medium_priority_count'], 1)  # 1 conflict
        self.assertEqual(response.data['low_priority_count'], 1)  # 1 general notification