from typing import Annotated

from fastapi import APIRouter, Body, Query
from sqlalchemy import select

from app.api import examples as EX
from app import models as m
from app.api.deps import CurrentUser, Entrepreneur, Session, Sweeps, owned_task
from app.core import clock
from app.core.errors import conflict, forbidden, not_found
from app.schemas import convert
from app.schemas.models import ConfirmPilotResponse, Pilot, PilotCreate, UserRole
from app.services import chats
from app.services import keys as key_rules
from app.services.notifications import notify, notify_developer

router = APIRouter()


async def _profile_id(session, user: m.User) -> str | None:
    res = await session.execute(select(m.DeveloperProfile.id).where(m.DeveloperProfile.user_id == user.id))
    return res.scalars().first()


async def _load(session, pilot_id: str) -> tuple[m.Pilot, m.Task]:
    pilot = await session.get(m.Pilot, pilot_id)
    if pilot is None:
        raise not_found("pilot_not_found")
    return pilot, await session.get(m.Task, pilot.task_id)


async def _as_owner(session, pilot_id: str, user: m.User) -> tuple[m.Pilot, m.Task]:
    pilot, task = await _load(session, pilot_id)
    if task.entrepreneur_id != user.id:
        raise forbidden("not_task_owner", "Подтверждать и отклонять работу может только заказчик.")
    return pilot, task


@router.post("/pilots", response_model=Pilot, status_code=201)
async def create_pilot(body: Annotated[PilotCreate, Body(openapi_examples=EX.PILOT_CREATE)], user: Entrepreneur, session: Session):
    task = await owned_task(session, body.taskId, user)
    if await session.get(m.DeveloperProfile, body.developerId) is None:
        raise not_found("developer_not_found")
    # The role swap is gone: the sides agree in the chat. An old swap id is still accepted and kept as a link.
    swap = await session.get(m.RoleSwap, body.roleSwapId) if body.roleSwapId else None
    if not task.is_open:
        raise conflict("task_not_open", f"Начать работу можно по опубликованной задаче (сейчас {task.status}).")
    await key_rules.ensure_not_locked_for(session, task, body.developerId)

    pilot = m.Pilot(
        task_id=task.id,
        developer_id=body.developerId,
        role_swap_id=swap.id if swap else None,
        kpi=(body.kpi or task.kpi or "").strip(),
        status="active",
        mentor_id=body.mentorId,
    )
    session.add(pilot)
    task.status = "in_pilot"
    await session.flush()
    await notify_developer(session, body.developerId, "pilot_started", f"Заказчик выбрал вас для работы по «{task.title}». Результат: {pilot.kpi or '—'}.")
    await chats.system_note(session, task, body.developerId, f"Работа началась. Как проверим результат: {pilot.kpi or 'не задано'}.", pilot)
    return convert.pilot(pilot)


@router.get("/pilots", response_model=list[Pilot])
async def list_pilots(user: CurrentUser, session: Session, role: UserRole | None = Query(None)):
    role = role or user.role
    if role == "developer":
        dev_id = await _profile_id(session, user)
        q = select(m.Pilot).where(m.Pilot.developer_id == dev_id)
    elif role == "entrepreneur":
        q = select(m.Pilot).join(m.Task, m.Task.id == m.Pilot.task_id).where(m.Task.entrepreneur_id == user.id)
    else:
        return []
    res = await session.execute(q.order_by(m.Pilot.created_at.desc()))
    return [convert.pilot(p) for p in res.scalars()]


@router.get("/pilots/{id}", response_model=Pilot)
async def get_pilot(id: str, user: CurrentUser, session: Session):
    pilot, task = await _load(session, id)
    if task.entrepreneur_id != user.id and pilot.developer_id != await _profile_id(session, user):
        raise forbidden("not_pilot_participant")
    return convert.pilot(pilot)


@router.post("/pilots/{id}/submit", response_model=Pilot)
async def submit_pilot(id: str, user: CurrentUser, session: Session):
    pilot, task = await _load(session, id)
    if pilot.developer_id != await _profile_id(session, user):
        raise forbidden("not_pilot_developer", "Отправить результат может только исполнитель пилота.")
    if pilot.status != "active":
        raise conflict("pilot_not_active", f"Отправить можно работу в процессе (сейчас {pilot.status}).")
    pilot.status = "awaiting_confirm"
    pilot.submitted_at = clock.now()
    await session.flush()
    await notify(
        session,
        task.entrepreneur_id,
        "pilot_awaiting_confirm",
        f"Исполнитель отправил результат по «{task.title}». Проверьте и подтвердите.",
    )
    await chats.system_note(session, task, pilot.developer_id, "Исполнитель отправил результат. Заказчик проверяет.", pilot)
    return convert.pilot(pilot)


@router.post(
    "/pilots/{id}/confirm",
    response_model=ConfirmPilotResponse,
    responses={409: {"description": "pain_locked"}},
    dependencies=[Sweeps],
)
async def confirm_pilot(id: str, user: Entrepreneur, session: Session):
    pilot, task = await _as_owner(session, id, user)
    if pilot.status != "awaiting_confirm":
        raise conflict("pilot_not_awaiting_confirm", f"Подтвердить можно после отправки исполнителем (сейчас {pilot.status}).")
    # Key first: a 409 pain_locked must leave the pilot untouched.
    key = await key_rules.grant_for_confirmed_pilot(session, pilot, task)
    pilot.status = "confirmed"
    pilot.closed_at = clock.now()
    task.status = "done"
    await session.flush()
    await notify_developer(session, pilot.developer_id, "pilot_confirmed", f"Заказчик подтвердил результат по «{task.title}».")
    # «Понравился пилот → в чат»: the confirm opens (or reuses) the chat with the developer.
    chat, _ = await chats.open_for_pilot(session, pilot, task, opened_by="confirm")
    return ConfirmPilotResponse(pilot=convert.pilot(pilot), key=convert.key(key) if key else None, chatId=chat.id)


@router.post("/pilots/{id}/fail", response_model=Pilot)
async def fail_pilot(id: str, user: Entrepreneur, session: Session):
    pilot, task = await _as_owner(session, id, user)
    if pilot.status not in ("active", "awaiting_confirm"):
        raise conflict("pilot_closed", f"Работа уже закрыта: {pilot.status}.")
    pilot.status = "failed"
    pilot.closed_at = clock.now()
    # The pain stays open for other developers; the timer keeps running.
    task.status = "matching" if task.expires_at and task.expires_at > clock.now() else "expired"
    await key_rules.revoke_for_failed_pilot(session, pilot, task)
    await session.flush()
    await notify_developer(session, pilot.developer_id, "pilot_failed", f"Работа по «{task.title}» не подтверждена заказчиком.")
    await chats.system_note(session, task, pilot.developer_id, "Заказчик не подтвердил результат. Задача снова открыта.", pilot)
    return convert.pilot(pilot)
