"""AI assistants (docs/api.md → «AI-ассистенты»). Routine helpers only: they never touch matching, order
access or keys. Subscription gating is not enforced on the prototype (allowed by docs/api.md)."""

from typing import Annotated

from fastapi import APIRouter, Body, File, UploadFile
from sqlalchemy import select

from app.api import examples as EX
from app import models as m
from app.api.deps import CurrentUser, Developer, Entrepreneur, Session, Sweeps, owned_task
from app.core import clock
from app.core.errors import forbidden, not_found
from app.schemas.models import (
    DemoPreflightRequest,
    DemoReviewRequest,
    DemoReviewResponse,
    DigestItem,
    DigestResponse,
    PilotIdRequest,
    PilotWeeklyResponse,
    QuestionsResponse,
    SimilarPilot,
    SimilarPilotsResponse,
    TaskIdRequest,
    TaskRewriteRequest,
    TaskRewriteResponse,
    TaskRewriteSuggestion,
    TranscribeResponse,
    TranslateRequest,
    TranslateResponse,
)
from app.services import voice
from app.services import keys as key_rules
from app.services import matching
from app.services import text as tx
from app.services.ai import TaskText, get_ai

router = APIRouter(prefix="/ai")


async def _owned_pilot(session, pilot_id: str, user: m.User) -> tuple[m.Pilot, m.Task]:
    pilot = await session.get(m.Pilot, pilot_id)
    if pilot is None:
        raise not_found("pilot_not_found")
    task = await session.get(m.Task, pilot.task_id)
    if task.entrepreneur_id != user.id:
        raise forbidden("not_task_owner")
    return pilot, task


async def _task_for_developer(session, task_id: str, profile: m.DeveloperProfile) -> m.Task:
    """A developer may read open orders and tasks of their own pilots."""
    task = await session.get(m.Task, task_id)
    if task is None:
        raise not_found("task_not_found")
    if task.is_open:
        return task
    mine = await session.execute(
        select(m.Pilot.id).where(m.Pilot.task_id == task.id, m.Pilot.developer_id == profile.id)
    )
    if mine.scalars().first() is None:
        raise forbidden("task_not_visible")
    return task


# ---------- entrepreneur ----------


@router.post("/demos/review", response_model=DemoReviewResponse)
async def demo_review(body: Annotated[DemoReviewRequest, Body(openapi_examples=EX.DEMO_REVIEW)], user: Entrepreneur, session: Session):
    pilot, task = await _owned_pilot(session, body.pilotId, user)
    return DemoReviewResponse(**await get_ai().demo_review(TaskText.of(task), pilot.kpi, body.demoText or "", body.demoUrl))


@router.post("/task-rewrite", response_model=TaskRewriteResponse)
async def task_rewrite(body: Annotated[TaskRewriteRequest, Body(openapi_examples=EX.TASK_REWRITE)], user: Entrepreneur, session: Session):
    """Suggestions only for the requested fields (the current constructor step); facts and numbers of the user are kept."""
    task = await owned_task(session, body.taskId, user)
    items = await get_ai().task_rewrite(TaskText.of(task), body.fields)
    return TaskRewriteResponse(suggestions=[TaskRewriteSuggestion(**i) for i in items])


@router.post("/pilot-weekly", response_model=PilotWeeklyResponse)
async def pilot_weekly(body: Annotated[PilotIdRequest, Body(openapi_examples=EX.PILOT_ID)], user: Entrepreneur, session: Session):
    pilot, task = await _owned_pilot(session, body.pilotId, user)
    days = max(1, (clock.now() - pilot.created_at).days)
    return PilotWeeklyResponse(**await get_ai().pilot_weekly(TaskText.of(task), pilot.status, days, pilot.kpi))


# ---------- both roles ----------


@router.post("/transcribe", response_model=TranscribeResponse, responses={503: {"description": "transcribe_unavailable"}})
async def transcribe(user: CurrentUser, audio: UploadFile = File(..., description="Запись голоса: webm, ogg, mp3, wav, m4a")):
    """Voice input: speech → text with Whisper. The text is only returned, nothing is stored."""
    return TranscribeResponse(text=await voice.transcribe(user.id, audio))


# ---------- developer ----------


@router.post("/chat/clarifying-questions", response_model=QuestionsResponse)
async def clarifying_questions(body: Annotated[TaskIdRequest, Body(openapi_examples=EX.TASK_ID_DEVELOPER)], profile: Developer, session: Session):
    task = await _task_for_developer(session, body.taskId, profile)
    return QuestionsResponse(questions=await get_ai().clarifying_questions(TaskText.of(task)))


@router.post("/demos/preflight", response_model=DemoReviewResponse)
async def demo_preflight(body: Annotated[DemoPreflightRequest, Body(openapi_examples=EX.DEMO_PREFLIGHT)], profile: Developer, session: Session):
    task = await _task_for_developer(session, body.taskId, profile)
    return DemoReviewResponse(**await get_ai().demo_review(TaskText.of(task), task.kpi, body.demoText, None))


@router.post("/translate", response_model=TranslateResponse)
async def translate(body: Annotated[TranslateRequest, Body(openapi_examples=EX.TRANSLATE)], _: Developer):
    return TranslateResponse(text=await get_ai().translate(body.text, body.direction))


@router.post("/similar-pilots", response_model=SimilarPilotsResponse)
async def similar_pilots(body: Annotated[TaskIdRequest, Body(openapi_examples=EX.TASK_ID_DEVELOPER)], profile: Developer, session: Session):
    task = await _task_for_developer(session, body.taskId, profile)
    res = await session.execute(
        select(m.Pilot, m.Task)
        .join(m.Task, m.Task.id == m.Pilot.task_id)
        .where(m.Pilot.status == "confirmed", m.Task.id != task.id)
    )
    items = []
    for pilot, done in res.all():
        sim = 1.0 if task.pain_id and done.pain_id == task.pain_id else tx.similarity(
            f"{task.title} {task.pain} {task.industry}", f"{done.title} {done.pain} {done.industry}"
        )
        if sim >= 0.1:
            items.append(SimilarPilot(pilotId=pilot.id, taskTitle=done.title, industry=done.industry, kpi=pilot.kpi, similarity=round(sim, 2)))
    items.sort(key=lambda i: -i.similarity)
    return SimilarPilotsResponse(items=items[:10])


@router.post("/digest", response_model=DigestResponse, dependencies=[Sweeps])
async def digest(profile: Developer, session: Session):
    items: list[DigestItem] = []
    now = clock.now()

    keys = await session.execute(
        select(m.Key).where(m.Key.holder_developer_id == profile.id, m.Key.revoked.is_(False), m.Key.expires_at > now)
    )
    for key in keys.scalars():
        if key.afk_warned_at:
            items.append(DigestItem(type="key_afk", text=f"Ключ «{key.pain_label}» под угрозой отзыва: откройте эксклюзивные заказы.", refId=key.id))
        elif key.days_left <= 3:
            items.append(DigestItem(type="key_expiring", text=f"Ключ «{key.pain_label}» истекает через {key.days_left} дн.", refId=key.id))

    pilots = await session.execute(
        select(m.Pilot, m.Task).join(m.Task, m.Task.id == m.Pilot.task_id)
        .where(m.Pilot.developer_id == profile.id, m.Pilot.status == "active")
    )
    for pilot, task in pilots.all():
        items.append(DigestItem(type="pilot_active", text=f"Работа «{task.title}»: результат — {pilot.kpi}. Отправьте его, когда будет готов.", refId=pilot.id))

    swaps = await session.execute(
        select(m.RoleSwap, m.Task).join(m.Task, m.Task.id == m.RoleSwap.task_id)
        .where(m.RoleSwap.developer_id == profile.id, m.RoleSwap.status == "pending", m.RoleSwap.developer_answers.is_(None))
    )
    for swap, task in swaps.all():
        items.append(DigestItem(type="role_swap_pending", text=f"Ждёт ваших ответов рокировка по «{task.title}».", refId=swap.id))

    open_tasks = await session.execute(select(m.Task).where(m.Task.status.in_(("published", "matching"))))
    keys_index = await key_rules.active_keys_index(session)
    [me] = await matching.load_developers(session, {profile.id})
    scored = []
    for task in open_tasks.scalars():
        key = keys_index.get((task.pain_id, tx.normalize_industry(task.industry)))
        if key_rules.access_for(key, profile.id) == "locked-by-other":
            continue
        percent, _, _ = matching.score(me, task)
        if percent >= 40:
            scored.append((percent, task))
    for percent, task in sorted(scored, key=lambda x: -x[0])[:3]:
        items.append(DigestItem(type="order_match", text=f"Совпадение {percent}% — «{task.title}».", refId=task.id))

    return DigestResponse(items=items)
