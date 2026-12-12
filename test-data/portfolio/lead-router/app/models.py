"""Domain models of the lead router."""

from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum

from pydantic import BaseModel, Field


class Channel(str, Enum):
    email = "email"
    site = "site"
    phone = "phone"
    messenger = "messenger"


class Department(str, Enum):
    sales = "sales"
    logistics = "logistics"
    claims = "claims"
    billing = "billing"
    support = "support"


class Priority(str, Enum):
    high = "high"
    normal = "normal"
    low = "low"


class LeadIn(BaseModel):
    """Incoming request as it arrives from a channel."""

    channel: Channel
    text: str = Field(min_length=3, max_length=5000)
    client_name: str | None = Field(default=None, max_length=200)
    client_contact: str | None = Field(default=None, max_length=200)


class Classification(BaseModel):
    department: Department
    confidence: float = Field(ge=0, le=1)
    priority: Priority
    matched: list[str] = Field(default_factory=list)


class Lead(BaseModel):
    id: str
    channel: Channel
    text: str
    client_name: str | None = None
    client_contact: str | None = None
    classification: Classification
    assignee: str
    received_at: datetime
    sla_deadline: datetime
    first_response_at: datetime | None = None

    @property
    def answered(self) -> bool:
        return self.first_response_at is not None

    def response_minutes(self) -> float | None:
        if self.first_response_at is None:
            return None
        return (self.first_response_at - self.received_at).total_seconds() / 60

    def is_lost(self, now: datetime | None = None) -> bool:
        """A lead is lost when nobody answered before its SLA deadline."""
        moment = now or datetime.now(timezone.utc)
        if self.first_response_at is not None:
            return self.first_response_at > self.sla_deadline
        return moment > self.sla_deadline


class Stats(BaseModel):
    total: int
    answered: int
    lost: int
    lost_share: float
    median_first_response_min: float | None
    by_department: dict[str, int]
