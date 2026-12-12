"""In-memory lead store with the metrics the pilot KPI is measured on."""

from __future__ import annotations

import statistics
import threading
import uuid
from collections import Counter
from datetime import datetime, timezone

from app.models import Lead, Stats


class LeadNotFound(KeyError):
    pass


class LeadStore:
    def __init__(self) -> None:
        self._leads: dict[str, Lead] = {}
        self._lock = threading.Lock()

    @staticmethod
    def new_id() -> str:
        return f"lead-{uuid.uuid4().hex[:10]}"

    def add(self, lead: Lead) -> Lead:
        with self._lock:
            self._leads[lead.id] = lead
        return lead

    def get(self, lead_id: str) -> Lead:
        try:
            return self._leads[lead_id]
        except KeyError as exc:
            raise LeadNotFound(lead_id) from exc

    def all(self) -> list[Lead]:
        return sorted(self._leads.values(), key=lambda lead: lead.received_at, reverse=True)

    def mark_answered(self, lead_id: str, at: datetime | None = None) -> Lead:
        with self._lock:
            lead = self.get(lead_id)
            if lead.first_response_at is None:
                lead.first_response_at = at or datetime.now(timezone.utc)
            return lead

    def stats(self, now: datetime | None = None) -> Stats:
        leads = list(self._leads.values())
        total = len(leads)
        answered = [lead for lead in leads if lead.answered]
        lost = [lead for lead in leads if lead.is_lost(now)]
        minutes = [m for m in (lead.response_minutes() for lead in answered) if m is not None]
        return Stats(
            total=total,
            answered=len(answered),
            lost=len(lost),
            lost_share=round(len(lost) / total, 3) if total else 0.0,
            median_first_response_min=round(statistics.median(minutes), 1) if minutes else None,
            by_department=dict(Counter(lead.classification.department.value for lead in leads)),
        )
