from django.test import TestCase
from django.contrib.auth import get_user_model
from .models import Team, TeamMember

User = get_user_model()


class TeamModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        # Note: In a real test, you'd need to create an Organization object
        # For now, we'll test the basic structure
        self.team = Team.objects.create(
            name="Test Team",
            description="A test team",
            created_by=self.user
        )

    def test_team_creation(self):
        self.assertEqual(self.team.name, "Test Team")
        self.assertEqual(self.team.description, "A test team")
        self.assertEqual(self.team.created_by, self.user)
        self.assertTrue(self.team.created_at)
        self.assertTrue(self.team.updated_at)

    def test_team_str(self):
        expected = f"Test Team ({self.team.organization.name})"
        self.assertEqual(str(self.team), expected)


class TeamMemberModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.team = Team.objects.create(
            name="Test Team",
            description="A test team",
            created_by=self.user
        )
        self.team_member = TeamMember.objects.create(
            team=self.team,
            user=self.user,
            role='lead'
        )

    def test_team_member_creation(self):
        self.assertEqual(self.team_member.team, self.team)
        self.assertEqual(self.team_member.user, self.user)
        self.assertEqual(self.team_member.role, 'lead')
        self.assertTrue(self.team_member.is_active)
        self.assertTrue(self.team_member.joined_at)

    def test_team_member_str(self):
        expected = f"{self.user.username} - {self.team.name} (lead)"
        self.assertEqual(str(self.team_member), expected)
