from datetime import datetime, timedelta, timezone

import pytest

from app.models import Channel, Classification, Department, Lead, Priority
from app.router import DUTY_MANAGER, Router
from app.storage import LeadNotFound, LeadStore

T0 = datetime(2026, 12, 1, 10, 0, tzinfo=timezone.utc)


def make_lead(lead_id: str, priority: Priority = Priority.normal, department: Department = Department.logistics) -> Lead:
    return Lead(
        id=lead_id,
        channel=Channel.site,
        text="доставка",
        classification=Classification(department=department, confidence=0.9, priority=priority),
        assignee="sidorov",
        received_at=T0,
        sla_deadline=Router.sla_deadline(T0, priority),
    )


def test_round_robin_inside_department():
    router = Router({Department.logistics: ["a", "b"]})
    assert [router.assign(Department.logistics, 0.9) for _ in range(4)] == ["a", "b", "a", "b"]


def test_low_confidence_and_unknown_department_go_to_duty():
    router = Router({Department.logistics: ["a"]})
    assert router.assign(Department.logistics, 0.2) == DUTY_MANAGER
    assert router.assign(Department.claims, 0.9) == DUTY_MANAGER


def test_router_needs_teams():
    with pytest.raises(ValueError):
        Router({})


@pytest.mark.parametrize(("priority", "minutes"), [(Priority.high, 10), (Priority.normal, 15), (Priority.low, 60)])
def test_sla_deadline(priority, minutes):
    assert Router.sla_deadline(T0, priority) == T0 + timedelta(minutes=minutes)


def test_lost_when_not_answered_before_deadline():
    lead = make_lead("l1")
    assert not lead.is_lost(T0 + timedelta(minutes=14))
    assert lead.is_lost(T0 + timedelta(minutes=16))


def test_stats_measure_the_pilot_kpi():
    store = LeadStore()
    for i in range(4):
        store.add(make_lead(f"l{i}"))
    store.mark_answered("l0", T0 + timedelta(minutes=5))
    store.mark_answered("l1", T0 + timedelta(minutes=12))
    store.mark_answered("l2", T0 + timedelta(minutes=30))  # answered, but after SLA → lost

    stats = store.stats(now=T0 + timedelta(hours=1))
    assert stats.total == 4
    assert stats.answered == 3
    assert stats.lost == 2  # l2 late, l3 never answered
    assert stats.lost_share == 0.5
    assert stats.median_first_response_min == 12.0
    assert stats.by_department == {"logistics": 4}


def test_mark_answered_keeps_first_response():
    store = LeadStore()
    store.add(make_lead("l1"))
    store.mark_answered("l1", T0 + timedelta(minutes=3))
    store.mark_answered("l1", T0 + timedelta(minutes=9))
    assert store.get("l1").response_minutes() == 3


def test_unknown_lead():
    with pytest.raises(LeadNotFound):
        LeadStore().mark_answered("nope")
