import pytest
from django.utils import timezone
from django.contrib.auth import get_user_model
from datetime import timedelta

from .models import Slot, Assignment
from hirethon_template.scheduling.services import GreedyFairnessSchedulerService
from hirethon_template.organizations.models import Organization
from hirethon_template.teams.models import Team, Member
from hirethon_template.availability.models import Availability
from hirethon_template.alerts.models import Alert

User = get_user_model()


@pytest.fixture
def user(db):
    return User.objects.create_user(
        email="user1@example.com",
        password="Pa$$w0rd!",
        name="User One"
    )


@pytest.fixture
def organization(user):
    return Organization.objects.create(name="Org", admin=user)


@pytest.fixture
def team(organization):
    return Team.objects.create(
        name="Test Team",
        organization=organization,
    )


@pytest.fixture
def slot(team):
    today = timezone.now().date()
    return Slot.objects.create(
        team=team,
        start=today,
        end=today,
        is_holiday=False,
        index=1,
    )


@pytest.fixture
def another_user(db):
    return User.objects.create_user(
        email="user2@example.com",
        password="Pa$$w0rd!",
        name="User Two"
    )


@pytest.fixture
def members(team, user, another_user):
    m1 = Member.objects.create(user=user, team=team, role="member", rest_gap_hours=24)
    m2 = Member.objects.create(user=another_user, team=team, role="member", rest_gap_hours=24)
    return m1, m2


@pytest.fixture
def fake_redis(monkeypatch):
    class FakeRedis:
        def __init__(self):
            self.store = {}

        def set(self, key, value, nx=False, ex=None):
            if nx and key in self.store:
                return False
            self.store[key] = value
            return True

        def delete(self, key):
            self.store.pop(key, None)

    def _fake_from_url(url):
        return FakeRedis()

    monkeypatch.setattr("hirethon_template.scheduling.services.redis.from_url", _fake_from_url)
    return True


def test_slot_creation(slot, team):
    assert slot.team == team
    assert slot.index == 1
    assert slot.start is not None
    assert slot.end is not None


def test_slot_str(slot):
    assert str(slot).startswith(slot.team.name)


def test_assignment_creation_and_str(slot, members):
    m1, _ = members
    assignment = Assignment.objects.create(slot=slot, member=m1, status="assigned")
    assert assignment.slot == slot
    assert assignment.member == m1
    assert assignment.status == "assigned"
    assert str(assignment).startswith(m1.user.name)


def _make_slots_for_month(team, year, month, days):
    slots = []
    for i, day in enumerate(days, start=1):
        date = timezone.datetime(year, month, day).date()
        slots.append(
            Slot.objects.create(team=team, start=date, end=date, index=day, is_holiday=False)
        )
    return slots


def test_generate_greedy_fairness_roster_assigns_all_slots(fake_redis, team, members):
    year = timezone.now().year
    month = timezone.now().month
    _make_slots_for_month(team, year, month, [1, 2])

    service = GreedyFairnessSchedulerService()
    result = service.generate_greedy_fairness_roster(str(team.id), year, month)

    assert result["success"] is True
    assert result["assignments_created"] == 2
    assert result["alerts_created"] == 0

    # Fairness: counts diff should be <= 1
    m1, m2 = members
    c1 = m1.get_assigned_days_count_for_month(year, month)
    c2 = m2.get_assigned_days_count_for_month(year, month)
    assert abs(c1 - c2) <= 1


def test_hard_unavailability_excludes_member(fake_redis, team, members):
    m1, m2 = members
    year = timezone.now().year
    month = timezone.now().month
    slots = _make_slots_for_month(team, year, month, [3])
    slot = slots[0]

    # m1 has a hard unavailability covering the slot day
    start_dt = timezone.make_aware(timezone.datetime(year, month, 3, 0, 0))
    end_dt = timezone.make_aware(timezone.datetime(year, month, 3, 23, 59))
    Availability.objects.create(member=m1, start=start_dt, end=end_dt, hard=True)

    service = GreedyFairnessSchedulerService()
    res = service.generate_greedy_fairness_roster(str(team.id), year, month)
    assert res["success"] is True
    assert res["assignments_created"] == 1
    assignment = Assignment.objects.get(slot=slot)
    assert assignment.member == m2


def test_rest_gap_is_respected(fake_redis, team, members):
    m1, m2 = members
    year = timezone.now().year
    month = timezone.now().month
    # Two slots on consecutive days
    s1, s2 = _make_slots_for_month(team, year, month, [10, 11])

    # Pre-assign m1 to first day
    Assignment.objects.create(slot=s1, member=m1, status="assigned")

    service = GreedyFairnessSchedulerService()
    res = service.generate_greedy_fairness_roster(str(team.id), year, month)
    assert res["success"] is True

    # Second day should prefer m2 due to m1's 24h rest gap
    a2 = Assignment.objects.get(slot=s2)
    assert a2.member == m2


def test_alert_created_when_no_eligible_members(fake_redis, team, members):
    m1, m2 = members
    year = timezone.now().year
    month = timezone.now().month
    slots = _make_slots_for_month(team, year, month, [20])
    slot = slots[0]

    # Both members hard-unavailable
    start_dt = timezone.make_aware(timezone.datetime(year, month, 20, 0, 0))
    end_dt = timezone.make_aware(timezone.datetime(year, month, 20, 23, 59))
    Availability.objects.create(member=m1, start=start_dt, end=end_dt, hard=True)
    Availability.objects.create(member=m2, start=start_dt, end=end_dt, hard=True)

    service = GreedyFairnessSchedulerService()
    res = service.generate_greedy_fairness_roster(str(team.id), year, month)

    assert res["success"] is True
    assert res["assignments_created"] == 0
    assert res["alerts_created"] == 1
    assert Alert.objects.filter(slot=slot, team=team).exists()
