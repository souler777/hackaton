"""Task lifecycle: AI review, publish, painId, «живость заявок» (docs/product.md):
таймер смысла (expiresAt), право на тишину (silence shortens expiry), заморозка (manual + many edits)."""

from datetime import timedelta

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app import models as m
from app.core import clock
from app.core.config import get_settings
from app.core.errors import ApiError, conflict
from app.services import text as tx
from app.services.ai import TaskText, get_ai
from app.services.notifications import notify

PAIN_SIMILARITY_THRESHOLD = 0.5
EDITABLE = {"draft", "published", "matching", "frozen", "expired"}


async def run_review(task: m.Task) -> dict:
    review = await get_ai().review_task(TaskText.of(task))
    task.ai_flags = review["aiFlags"]
    task.unrealistic = review["unrealistic"]
    return review


def apply_write(task: m.Task, data: dict) -> None:
    mapping = {"expectedResult": "expected_result"}
    for field, value in data.items():
        if field == "budget":
            # 0 or an explicit null both mean «по договорённости»
            task.budget = value or None
        elif value is not None:
            setattr(task, mapping.get(field, field), value)


async def record_edit(session: AsyncSession, task: m.Task) -> None:
    if task.status not in EDITABLE:
        raise conflict("task_locked", "Задачу в пилоте или завершённую править нельзя.")
    task.edit_count += 1
    s = get_settings()
    edits_after_publish = task.edit_count - task.edits_at_publish
    if task.is_open and edits_after_publish >= s.TASK_FREEZE_EDIT_THRESHOLD:
        await freeze(session, task, "Много правок, а исполнителя нет: сузьте задачу или поставьте на паузу.", auto=True)


async def assign_pain_id(session: AsyncSession, task: m.Task) -> str:
    """Stable pain id. Similar pains in the same industry share an id, so one key covers «похожие заказы»."""
    if task.pain_id:
        return task.pain_id
    industry = tx.normalize_industry(task.industry)
    res = await session.execute(
        select(m.Task).where(m.Task.pain_id.is_not(None), m.Task.id != task.id)
    )
    best, best_score = None, 0.0
    for other in res.scalars():
        if tx.normalize_industry(other.industry) != industry:
            continue
        score = tx.similarity(task.pain or task.title, other.pain or other.title)
        if score > best_score:
            best, best_score = other, score
    if best and best_score >= PAIN_SIMILARITY_THRESHOLD:
        task.pain_id = best.pain_id
    else:
        task.pain_id = f"pain-{tx.slug(task.pain or task.title)}-{tx.slug(industry, 20)}"
    return task.pain_id


async def publish(session: AsyncSession, task: m.Task, force: bool) -> m.Task:
    if task.status not in ("draft", "expired"):
        raise conflict("task_not_draft", f"Опубликовать можно черновик или протухшую задачу (сейчас {task.status}).")
    review = await run_review(task)
    if task.unrealistic and not force:
        raise ApiError(
            400,
            "task_unrealistic",
            {"message": "AI: ТЗ нереалистично. Исправьте или опубликуйте с force=true.", **review},
        )
    s = get_settings()
    now = clock.now()
    await assign_pain_id(session, task)
    # The owner may publish past the AI verdict, but the card says so to developers.
    task.published_forced = bool(task.unrealistic and force)
    task.status = "published"
    task.published_at = now
    task.expires_at = now + timedelta(days=s.TASK_TTL_DAYS)
    task.edits_at_publish = task.edit_count
    task.expiring_warned = False
    task.silence_penalized = False
    return task


async def freeze(session: AsyncSession, task: m.Task, reason: str | None, auto: bool = False) -> m.Task:
    if task.frozen:
        return task
    if not task.is_open and task.status != "draft":
        raise conflict("task_not_freezable", f"Заморозить можно открытую задачу (сейчас {task.status}).")
    now = clock.now()
    task.status_before_freeze = task.status
    task.frozen_remaining_seconds = int((task.expires_at - now).total_seconds()) if task.expires_at else None
    task.frozen = True
    task.frozen_reason = reason or "Пауза по решению заказчика."
    task.status = "frozen"
    if auto:
        await notify(session, task.entrepreneur_id, "task_frozen", f"Задача «{task.title}» заморожена: {task.frozen_reason}")
    return task


def unfreeze(task: m.Task) -> m.Task:
    if not task.frozen:
        raise conflict("task_not_frozen")
    s = get_settings()
    now = clock.now()
    task.status = task.status_before_freeze or "draft"
    if task.status in ("published", "matching"):
        # The meaning timer was paused while frozen; give back what was left (at least one day).
        remaining = task.frozen_remaining_seconds or s.TASK_TTL_DAYS * 86400
        task.expires_at = now + timedelta(seconds=max(remaining, 86400))
    task.frozen = False
    task.frozen_reason = None
    task.frozen_remaining_seconds = None
    task.status_before_freeze = None
    task.edits_at_publish = task.edit_count
    return task


async def sweep(session: AsyncSession) -> None:
    s = get_settings()
    now = clock.now()
    res = await session.execute(select(m.Task).where(m.Task.status.in_(("published", "matching"))))
    for task in res.scalars().all():
        if not task.expires_at:
            continue
        # Право на тишину: an unanswered question ages the task faster (once per question).
        if (
            task.last_question_at
            and (not task.last_answer_at or task.last_answer_at < task.last_question_at)
            and now - task.last_question_at >= timedelta(hours=s.TASK_SILENCE_HOURS)
            and not task.silence_penalized
        ):
            task.expires_at -= timedelta(days=s.TASK_SILENCE_PENALTY_DAYS)
            task.silence_penalized = True
            await notify(
                session,
                task.entrepreneur_id,
                "silence_warning",
                f"По задаче «{task.title}» вопрос исполнителя без ответа больше {s.TASK_SILENCE_HOURS} ч — срок жизни сокращён.",
            )
        if task.expires_at <= now:
            task.status = "expired"
            await notify(session, task.entrepreneur_id, "task_expired", f"Задача «{task.title}» протухла: никто не взял её вовремя.")
        elif task.expires_at - now <= timedelta(days=s.TASK_EXPIRING_WARN_DAYS) and not task.expiring_warned:
            task.expiring_warned = True
            days = max(1, (task.expires_at - now).days)
            await notify(session, task.entrepreneur_id, "task_expiring", f"Задача «{task.title}» протухнет через {days} дн.")
