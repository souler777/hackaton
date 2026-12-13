"""Work results (deliverables): the developer hands in a repository link or files; both sides can ask the AI
to look at them. Code (GitHub or ZIP) goes through the code review; documents are read and compared with
the goal of the work."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app import models as m
from app.core.errors import ApiError, forbidden, not_found
from app.services import extract, files
from app.services.ai import TaskText, get_ai


async def developer_profile_id(session: AsyncSession, user: m.User) -> str | None:
    if user.role != "developer":
        return None
    return (
        await session.execute(select(m.DeveloperProfile.id).where(m.DeveloperProfile.user_id == user.id))
    ).scalars().first()


async def load(session: AsyncSession, pilot_id: str | None, user: m.User) -> tuple[m.Pilot, m.Task, str]:
    """The work and the caller's side in it: entrepreneur | developer. Strangers get 404."""
    pilot = await session.get(m.Pilot, pilot_id) if pilot_id else None
    if pilot is None:
        raise not_found("pilot_not_found")
    task = await session.get(m.Task, pilot.task_id)
    if task.entrepreneur_id == user.id:
        return pilot, task, "entrepreneur"
    if pilot.developer_id == await developer_profile_id(session, user):
        return pilot, task, "developer"
    raise not_found("pilot_not_found")


async def is_participant(session: AsyncSession, pilot_id: str | None, user: m.User) -> bool:
    try:
        await load(session, pilot_id, user)
        return True
    except ApiError:
        return False


def ensure_open(pilot: m.Pilot) -> None:
    if pilot.status not in ("active", "awaiting_confirm"):
        raise ApiError(409, "pilot_closed", "Работа уже закрыта — результат сдать нельзя.")


def ensure_developer(role: str) -> None:
    if role != "developer":
        raise forbidden("not_pilot_developer", "Сдать результат может только исполнитель этой работы.")


async def list_for(session: AsyncSession, pilot_id: str) -> list[m.Deliverable]:
    res = await session.execute(
        select(m.Deliverable).where(m.Deliverable.pilot_id == pilot_id).order_by(m.Deliverable.created_at)
    )
    return list(res.scalars())


async def review_document(d: m.Deliverable, f: m.StoredFile, pilot: m.Pilot, task: m.Task) -> None:
    """Read the document and compare it with the goal of the work. Result goes into d.ai_summary."""
    text = extract.text_of(f.name, files.read_bytes(f))
    if len(text.strip()) < 20:
        d.ai_status = "failed"
        d.ai_summary = {
            "error": "AI не смог прочитать этот формат. Скачайте файл и проверьте вручную — "
            "AI читает текст, PDF, DOCX, XLSX и файлы с кодом.",
        }
        return
    result = await get_ai().demo_review(TaskText.of(task), pilot.kpi, f"Файл «{f.name}»:\n{text}", None)
    d.ai_status = "done"
    d.ai_summary = {**result, "chars": len(text)}
