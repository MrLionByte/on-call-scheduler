import redis
from django.conf import settings
from django.db import transaction
from django.utils import timezone
from datetime import timedelta
from typing import List, Optional
from hirethon_template.scheduling.models import Slot, Assignment
from hirethon_template.teams.models import Member
from hirethon_template.availability.models import Availability
from hirethon_template.alerts.models import Alert


class GreedyFairnessSchedulerService:
    """
    Service implementing the Greedy Fairness Auto-Roster algorithm.
    Ensures equal and fair distribution of on-call duties among members
    while respecting hard unavailability and rest gap constraints.
    """

    def __init__(self):
        self.redis_client = redis.from_url(settings.CELERY_BROKER_URL)

    def generate_greedy_fairness_roster(self, team_id: str, year: int, month: int) -> dict:
        from teams.models import Team

        team = Team.objects.get(id=team_id)
        slots = Slot.objects.filter(
            team=team,
            start__year=year,
            start__month=month
        ).order_by('start')

        if not slots.exists():
            return {
                'success': False,
                'error': 'No slots found for the specified month. Generate slots first.'
            }

        lock_key = f"roster_generation_{team_id}_{year}_{month}"

        try:
            with self._get_redis_lock(lock_key, timeout=300):
                return self._generate_roster_with_lock(team, slots, year, month)
        except Exception as e:
            return {
                'success': False,
                'error': f'Failed to generate roster: {str(e)}'
            }


    def _get_redis_lock(self, key: str, timeout: int = 300):
        import time
        from contextlib import contextmanager

        @contextmanager
        def _lock():
            lock_acquired = False
            start_time = time.time()
            while not lock_acquired and (time.time() - start_time) < timeout:
                lock_acquired = self.redis_client.set(
                    key,
                    timezone.now().isoformat(),
                    nx=True,
                    ex=timeout
                )
                if not lock_acquired:
                    time.sleep(0.1)
            if not lock_acquired:
                raise Exception("Could not acquire lock for roster generation")
            try:
                yield
            finally:
                self.redis_client.delete(key)

        return _lock()

    # ---------------------------------------------------------------------
    # INTERNAL: Core roster generation
    # ---------------------------------------------------------------------
    def _generate_roster_with_lock(self, team, slots, year: int, month: int) -> dict:
        members = team.members.all()
        if not members.exists():
            return {'success': False, 'error': 'No members found in the team'}

        assignments_created = []
        alerts_created = []

        with transaction.atomic():
            # Clear old assignments for the month
            Assignment.objects.filter(
                slot__team=team,
                slot__start__year=year,
                slot__start__month=month
            ).delete()

            # Process each slot greedily
            for slot in slots:
                result = self._assign_member_to_slot(slot, members, year, month)

                if result['success']:
                    assignments_created.append(result['assignment'])
                else:
                    alert = Alert.objects.create(
                        team=team,
                        slot=slot,
                        message=f"No eligible member found for {slot.start}",
                        resolved=False
                    )
                    alerts_created.append(alert)

        return {
            'success': True,
            'assignments_created': len(assignments_created),
            'alerts_created': len(alerts_created),
            'assignments': assignments_created,
            'alerts': alerts_created
        }

    def _assign_member_to_slot(self, slot: Slot, members: List[Member], year: int, month: int) -> dict:
        eligible_members = self._get_eligible_members(slot, members)
        if not eligible_members:
            return {'success': False, 'error': 'No eligible members found'}

        fair_member = self._select_fairest_member(eligible_members, year, month)
        if not fair_member:
            return {'success': False, 'error': 'Could not determine fairest member'}

        assignment = Assignment.objects.create(
            slot=slot,
            member=fair_member,
            status='assigned'
        )
        return {'success': True, 'assignment': assignment}

    
    def _get_eligible_members(self, slot: Slot, members: List[Member]) -> List[Member]:
        eligible = []
        for member in members:
            conflict = Availability.objects.filter(
                member=member,
                hard=True,
                start__lte=slot.start,
                end__gte=slot.end
            ).exists()
            if conflict:
                continue

            if self._respects_rest_gap(member, slot):
                eligible.append(member)

        return eligible


    def _respects_rest_gap(self, member: Member, slot: Slot) -> bool:
        if member.rest_gap_hours <= 0:
            return True

        gap_start = slot.start - timedelta(hours=member.rest_gap_hours)
        gap_end = slot.start + timedelta(hours=member.rest_gap_hours)

        recent = Assignment.objects.filter(
            member=member,
            slot__start__gte=gap_start,
            slot__start__lte=gap_end,
            status__in=['assigned', 'pending_swap']
        ).exists()
        return not recent

    # ---------------------------------------------------------------------
    # INTERNAL: Simple greedy fairness selection
    # ---------------------------------------------------------------------
    def _select_fairest_member(self, eligible_members: List[Member], year: int, month: int) -> Optional[Member]:
        """
        Pick the member with the fewest total assignments for the given month.
        """
        if not eligible_members:
            return None

        counts = [
            (member.get_assigned_days_count_for_month(year, month), member)
            for member in eligible_members
        ]
        counts.sort(key=lambda x: x[0])
        return counts[0][1] if counts else None
