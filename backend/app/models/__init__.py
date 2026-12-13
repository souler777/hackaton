"""ORM entities. Field names in the API (camelCase) are mapped in app/schemas."""

import math
from datetime import datetime

from sqlalchemy import JSON, Boolean, Float, ForeignKey, Index, Integer, String, Text, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core import clock
from app.db.base import Base, UTCDateTime, new_id


def _now() -> datetime:
    return clock.now()


class User(Base):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(String(40), primary_key=True, default=lambda: new_id("u"))
    email: Mapped[str] = mapped_column(String(320), unique=True, index=True)
    # None for accounts created through a magic link (no password).
    password_hash: Mapped[str | None] = mapped_column(String(100))
    display_name: Mapped[str] = mapped_column(String(200))
    role: Mapped[str | None] = mapped_column(String(20))
    work_format: Mapped[str | None] = mapped_column(String(20))
    company_verified: Mapped[bool] = mapped_column(Boolean, default=False)
    # Entrepreneur profile (editable): legal entity name and a contact phone.
    company_name: Mapped[str | None] = mapped_column(String(300))
    phone: Mapped[str | None] = mapped_column(String(40))
    created_at: Mapped[datetime] = mapped_column(UTCDateTime, default=_now)

    profile: Mapped["DeveloperProfile | None"] = relationship(back_populates="user", uselist=False)


class DeveloperProfile(Base):
    __tablename__ = "developer_profiles"

    id: Mapped[str] = mapped_column(String(40), primary_key=True, default=lambda: new_id("dev"))
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), unique=True)
    name: Mapped[str] = mapped_column(String(200))
    company: Mapped[str | None] = mapped_column(String(200))
    created_at: Mapped[datetime] = mapped_column(UTCDateTime, default=_now)

    user: Mapped[User] = relationship(back_populates="profile")
    proofs: Mapped[list["Proof"]] = relationship(
        back_populates="developer", cascade="all, delete-orphan", order_by="Proof.created_at.desc()"
    )
    categories: Mapped[list["ExpertiseCategory"]] = relationship(
        back_populates="developer", cascade="all, delete-orphan", order_by="ExpertiseCategory.score.desc()"
    )


class Proof(Base):
    __tablename__ = "proofs"

    id: Mapped[str] = mapped_column(String(40), primary_key=True, default=lambda: new_id("proof"))
    developer_id: Mapped[str] = mapped_column(ForeignKey("developer_profiles.id", ondelete="CASCADE"), index=True)
    kind: Mapped[str] = mapped_column(String(20))
    title: Mapped[str] = mapped_column(String(300))
    url: Mapped[str | None] = mapped_column(String(1000))
    note: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(UTCDateTime, default=_now)

    developer: Mapped[DeveloperProfile] = relationship(back_populates="proofs")


class ExpertiseCategory(Base):
    __tablename__ = "expertise_categories"

    id: Mapped[str] = mapped_column(String(40), primary_key=True, default=lambda: new_id("cat"))
    developer_id: Mapped[str] = mapped_column(ForeignKey("developer_profiles.id", ondelete="CASCADE"), index=True)
    name: Mapped[str] = mapped_column(String(200))
    score: Mapped[float] = mapped_column(Float, default=0)
    verdict: Mapped[str] = mapped_column(String(20), default="weak")
    evidence_ids: Mapped[list[str]] = mapped_column(JSON, default=list)
    ai_rationale: Mapped[str] = mapped_column(Text, default="")

    developer: Mapped[DeveloperProfile] = relationship(back_populates="categories")


class Task(Base):
    __tablename__ = "tasks"

    id: Mapped[str] = mapped_column(String(40), primary_key=True, default=lambda: new_id("task"))
    entrepreneur_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    title: Mapped[str] = mapped_column(String(1000), default="")
    industry: Mapped[str] = mapped_column(String(200), default="")
    pain: Mapped[str] = mapped_column(Text, default="")
    constraints: Mapped[str] = mapped_column(Text, default="")
    expected_result: Mapped[str] = mapped_column(Text, default="")
    kpi: Mapped[str] = mapped_column(Text, default="")
    # Price the entrepreneur is ready to pay, in rubles (None = by agreement).
    budget: Mapped[int | None] = mapped_column(Integer)
    status: Mapped[str] = mapped_column(String(20), default="draft", index=True)
    ai_flags: Mapped[list[str]] = mapped_column(JSON, default=list)
    unrealistic: Mapped[bool] = mapped_column(Boolean, default=False)
    pain_id: Mapped[str | None] = mapped_column(String(120), index=True)
    # Published past the AI verdict («опубликовать всё равно») — shown as a mark on the card.
    published_forced: Mapped[bool] = mapped_column(Boolean, default=False)

    published_at: Mapped[datetime | None] = mapped_column(UTCDateTime)
    expires_at: Mapped[datetime | None] = mapped_column(UTCDateTime)
    edit_count: Mapped[int] = mapped_column(Integer, default=0)
    edits_at_publish: Mapped[int] = mapped_column(Integer, default=0)
    frozen: Mapped[bool] = mapped_column(Boolean, default=False)
    frozen_reason: Mapped[str | None] = mapped_column(String(500))
    frozen_remaining_seconds: Mapped[int | None] = mapped_column(Integer)
    status_before_freeze: Mapped[str | None] = mapped_column(String(20))
    last_question_at: Mapped[datetime | None] = mapped_column(UTCDateTime)
    last_answer_at: Mapped[datetime | None] = mapped_column(UTCDateTime)
    expiring_warned: Mapped[bool] = mapped_column(Boolean, default=False)
    silence_penalized: Mapped[bool] = mapped_column(Boolean, default=False)

    created_at: Mapped[datetime] = mapped_column(UTCDateTime, default=_now)
    updated_at: Mapped[datetime] = mapped_column(UTCDateTime, default=_now, onupdate=_now)

    @property
    def is_open(self) -> bool:
        """Visible in the order feed and open for role-swap / pilot."""
        return self.status in ("published", "matching")


class RoleSwap(Base):
    __tablename__ = "role_swaps"

    id: Mapped[str] = mapped_column(String(40), primary_key=True, default=lambda: new_id("swap"))
    task_id: Mapped[str] = mapped_column(ForeignKey("tasks.id", ondelete="CASCADE"), index=True)
    developer_id: Mapped[str] = mapped_column(ForeignKey("developer_profiles.id", ondelete="CASCADE"), index=True)
    entrepreneur_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    status: Mapped[str] = mapped_column(String(20), default="pending")
    entrepreneur_answers: Mapped[list[str] | None] = mapped_column(JSON)
    developer_answers: Mapped[list[str] | None] = mapped_column(JSON)
    verdict_note: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(UTCDateTime, default=_now)


class Pilot(Base):
    __tablename__ = "pilots"

    id: Mapped[str] = mapped_column(String(40), primary_key=True, default=lambda: new_id("pilot"))
    task_id: Mapped[str] = mapped_column(ForeignKey("tasks.id", ondelete="CASCADE"), index=True)
    developer_id: Mapped[str] = mapped_column(ForeignKey("developer_profiles.id", ondelete="CASCADE"), index=True)
    role_swap_id: Mapped[str | None] = mapped_column(ForeignKey("role_swaps.id", ondelete="SET NULL"))
    kpi: Mapped[str] = mapped_column(Text, default="")
    status: Mapped[str] = mapped_column(String(20), default="active", index=True)
    mentor_id: Mapped[str | None] = mapped_column(String(40))
    created_at: Mapped[datetime] = mapped_column(UTCDateTime, default=_now)
    submitted_at: Mapped[datetime | None] = mapped_column(UTCDateTime)
    closed_at: Mapped[datetime | None] = mapped_column(UTCDateTime)

    task: Mapped[Task] = relationship()


class Key(Base):
    __tablename__ = "keys"
    __table_args__ = (
        # One active key per (painId, industry) — enforced by the database, not only by code.
        Index(
            "uq_keys_active_pain",
            "pain_id",
            "industry",
            unique=True,
            sqlite_where=text("revoked = 0"),
            postgresql_where=text("revoked = false"),
        ),
    )

    id: Mapped[str] = mapped_column(String(40), primary_key=True, default=lambda: new_id("key"))
    pain_id: Mapped[str] = mapped_column(String(120))
    pain_label: Mapped[str] = mapped_column(String(1000))
    industry: Mapped[str] = mapped_column(String(200))
    holder_developer_id: Mapped[str] = mapped_column(
        ForeignKey("developer_profiles.id", ondelete="CASCADE"), index=True
    )
    pilot_id: Mapped[str | None] = mapped_column(ForeignKey("pilots.id", ondelete="SET NULL"))
    granted_at: Mapped[datetime] = mapped_column(UTCDateTime, default=_now)
    expires_at: Mapped[datetime] = mapped_column(UTCDateTime)
    confirmed_effect: Mapped[str] = mapped_column(Text, default="")
    revoked: Mapped[bool] = mapped_column(Boolean, default=False)
    revoked_at: Mapped[datetime | None] = mapped_column(UTCDateTime)
    revoked_reason: Mapped[str | None] = mapped_column(String(40))
    last_order_touch_at: Mapped[datetime | None] = mapped_column(UTCDateTime)
    afk_warned_at: Mapped[datetime | None] = mapped_column(UTCDateTime)

    @property
    def days_left(self) -> int:
        if self.revoked:
            return 0
        seconds = (self.expires_at - clock.now()).total_seconds()
        return max(0, math.ceil(seconds / 86400))

    @property
    def is_active(self) -> bool:
        return not self.revoked and self.expires_at > clock.now()


class CodeReview(Base):
    """AI + static review of a developer's project (GitHub repo or ZIP). The report is public."""

    __tablename__ = "code_reviews"

    id: Mapped[str] = mapped_column(String(40), primary_key=True, default=lambda: new_id("cr"))
    developer_id: Mapped[str] = mapped_column(ForeignKey("developer_profiles.id", ondelete="CASCADE"), index=True)
    proof_id: Mapped[str | None] = mapped_column(ForeignKey("proofs.id", ondelete="SET NULL"))
    source: Mapped[str] = mapped_column(String(10))  # github | upload
    # profile: evidence for the developer's skills (public); deliverable: a result handed in for a work (private)
    purpose: Mapped[str] = mapped_column(String(20), default="profile", server_default="profile")
    pilot_id: Mapped[str | None] = mapped_column(ForeignKey("pilots.id", ondelete="CASCADE"), index=True)
    repo_url: Mapped[str | None] = mapped_column(String(500))
    name: Mapped[str] = mapped_column(String(300), default="")
    commit_sha: Mapped[str | None] = mapped_column(String(64))
    status: Mapped[str] = mapped_column(String(20), default="queued", index=True)
    stage: Mapped[str] = mapped_column(String(200), default="В очереди")
    progress: Mapped[int] = mapped_column(Integer, default=0)
    error_code: Mapped[str | None] = mapped_column(String(60))
    error: Mapped[str | None] = mapped_column(Text)
    overall_score: Mapped[int | None] = mapped_column(Integer)
    level: Mapped[str | None] = mapped_column(String(20))
    report: Mapped[dict | None] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(UTCDateTime, default=_now)
    started_at: Mapped[datetime | None] = mapped_column(UTCDateTime)
    finished_at: Mapped[datetime | None] = mapped_column(UTCDateTime)


class Chat(Base):
    """Conversation between the task owner and the pilot's developer. One chat per (task, developer)."""

    __tablename__ = "chats"
    __table_args__ = (Index("uq_chats_task_developer", "task_id", "developer_id", unique=True),)

    id: Mapped[str] = mapped_column(String(40), primary_key=True, default=lambda: new_id("chat"))
    task_id: Mapped[str] = mapped_column(ForeignKey("tasks.id", ondelete="CASCADE"), index=True)
    pilot_id: Mapped[str | None] = mapped_column(ForeignKey("pilots.id", ondelete="SET NULL"))
    entrepreneur_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    developer_id: Mapped[str] = mapped_column(ForeignKey("developer_profiles.id", ondelete="CASCADE"), index=True)
    created_at: Mapped[datetime] = mapped_column(UTCDateTime, default=_now)
    last_message_at: Mapped[datetime | None] = mapped_column(UTCDateTime)
    entrepreneur_read_at: Mapped[datetime | None] = mapped_column(UTCDateTime)
    developer_read_at: Mapped[datetime | None] = mapped_column(UTCDateTime)


class ChatMessage(Base):
    __tablename__ = "chat_messages"
    __table_args__ = (Index("ix_chat_messages_chat_created", "chat_id", "created_at"),)

    id: Mapped[str] = mapped_column(String(40), primary_key=True, default=lambda: new_id("msg"))
    chat_id: Mapped[str] = mapped_column(ForeignKey("chats.id", ondelete="CASCADE"))
    sender_user_id: Mapped[str | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))
    sender_role: Mapped[str] = mapped_column(String(20))  # entrepreneur | developer | system
    text: Mapped[str] = mapped_column(Text)
    file_id: Mapped[str | None] = mapped_column(ForeignKey("stored_files.id", ondelete="SET NULL"))
    created_at: Mapped[datetime] = mapped_column(UTCDateTime, default=_now)


class StoredFile(Base):
    """A file a participant sent: a chat attachment or a work result. Bytes live on disk (FILES_DIR)."""

    __tablename__ = "stored_files"

    id: Mapped[str] = mapped_column(String(40), primary_key=True, default=lambda: new_id("file"))
    owner_user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    chat_id: Mapped[str | None] = mapped_column(ForeignKey("chats.id", ondelete="CASCADE"), index=True)
    pilot_id: Mapped[str | None] = mapped_column(ForeignKey("pilots.id", ondelete="CASCADE"), index=True)
    name: Mapped[str] = mapped_column(String(300))
    size: Mapped[int] = mapped_column(Integer)
    mime: Mapped[str] = mapped_column(String(120), default="application/octet-stream")
    sha256: Mapped[str] = mapped_column(String(64))
    path: Mapped[str] = mapped_column(String(300))
    created_at: Mapped[datetime] = mapped_column(UTCDateTime, default=_now)


class Deliverable(Base):
    """A work result handed in by the developer: a repository link or a file, with an optional AI look."""

    __tablename__ = "deliverables"

    id: Mapped[str] = mapped_column(String(40), primary_key=True, default=lambda: new_id("dlv"))
    pilot_id: Mapped[str] = mapped_column(ForeignKey("pilots.id", ondelete="CASCADE"), index=True)
    kind: Mapped[str] = mapped_column(String(10))  # repo | file
    url: Mapped[str | None] = mapped_column(String(500))
    file_id: Mapped[str | None] = mapped_column(ForeignKey("stored_files.id", ondelete="SET NULL"))
    note: Mapped[str] = mapped_column(Text, default="")
    review_id: Mapped[str | None] = mapped_column(ForeignKey("code_reviews.id", ondelete="SET NULL"))
    ai_status: Mapped[str] = mapped_column(String(20), default="none")  # none | running | done | failed
    ai_summary: Mapped[dict | None] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(UTCDateTime, default=_now)


class MagicLink(Base):
    """One-time sign-in link. Only the SHA-256 of the token is stored."""

    __tablename__ = "magic_links"

    id: Mapped[str] = mapped_column(String(40), primary_key=True, default=lambda: new_id("ml"))
    email: Mapped[str] = mapped_column(String(320), index=True)
    token_hash: Mapped[str] = mapped_column(String(64), unique=True)
    display_name: Mapped[str | None] = mapped_column(String(200))
    created_at: Mapped[datetime] = mapped_column(UTCDateTime, default=_now)
    expires_at: Mapped[datetime] = mapped_column(UTCDateTime)
    used_at: Mapped[datetime | None] = mapped_column(UTCDateTime)
    superseded_at: Mapped[datetime | None] = mapped_column(UTCDateTime)


class Notification(Base):
    __tablename__ = "notifications"

    id: Mapped[str] = mapped_column(String(40), primary_key=True, default=lambda: new_id("ntf"))
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    type: Mapped[str] = mapped_column(String(40))
    text: Mapped[str] = mapped_column(Text)
    read: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(UTCDateTime, default=_now)


__all__ = [
    "Base",
    "User",
    "DeveloperProfile",
    "Proof",
    "ExpertiseCategory",
    "Task",
    "RoleSwap",
    "Pilot",
    "Key",
    "CodeReview",
    "Chat",
    "ChatMessage",
    "StoredFile",
    "Deliverable",
    "MagicLink",
    "Notification",
]
