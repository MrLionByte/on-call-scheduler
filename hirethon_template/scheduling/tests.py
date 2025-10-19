import pytest
from django.utils import timezone
from django.contrib.auth import get_user_model
from .models import Slot
from hirethon_template.teams.models import Team

User = get_user_model()


@pytest.fixture
def user(db):
    return User.objects.create_user(
        username="tes00ser",
        email="tes00ser@example.com",
        password="test00s123"
    )


@pytest.fixture
def team(user):
    return Team.objects.create(
        name="Test Team",
        created_by=user
    )


@pytest.fixture
def slot(team):
    return Slot.objects.create(
        team=team,
        start=timezone.now().date(),
        end=timezone.now().date(),
        is_holiday=False,
        index=1
    )


def test_slot_creation(slot, team):
    assert slot.team == team
    assert slot.index == 1
    assert slot.start is not None
    assert slot.end is not None


def test_slot_str(slot):
    assert str(slot).startswith(slot.team.name)
