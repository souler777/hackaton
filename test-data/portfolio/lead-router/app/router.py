"""Routing: SLA deadline by priority and round-robin assignment inside a department."""

from __future__ import annotations

import itertools
import threading
from datetime import datetime, timedelta

from app.models import Department, Priority

# First-response SLA, minutes. The pilot KPI is «first response within 15 minutes».
SLA_MINUTES: dict[Priority, int] = {
    Priority.high: 10,
    Priority.normal: 15,
    Priority.low: 60,
}

# Low-confidence leads go to a duty manager instead of a department queue.
DUTY_MANAGER = "duty"
MIN_CONFIDENCE = 0.35


class Router:
    """Thread-safe round robin over the managers of each department."""

    def __init__(self, teams: dict[Department, list[str]]):
        if not teams:
            raise ValueError("at least one department team is required")
        self._teams = {dep: list(people) for dep, people in teams.items() if people}
        self._cycles = {dep: itertools.cycle(people) for dep, people in self._teams.items()}
        self._lock = threading.Lock()

    @property
    def teams(self) -> dict[Department, list[str]]:
        return {dep: list(people) for dep, people in self._teams.items()}

    def assign(self, department: Department, confidence: float) -> str:
        if confidence < MIN_CONFIDENCE or department not in self._cycles:
            return DUTY_MANAGER
        with self._lock:
            return next(self._cycles[department])

    @staticmethod
    def sla_deadline(received_at: datetime, priority: Priority) -> datetime:
        return received_at + timedelta(minutes=SLA_MINUTES[priority])


DEFAULT_TEAMS: dict[Department, list[str]] = {
    Department.sales: ["ivanova", "petrov"],
    Department.logistics: ["sidorov", "kuznetsova", "orlov"],
    Department.claims: ["smirnova"],
    Department.billing: ["fedorova"],
    Department.support: ["volkov", "egorova"],
}
