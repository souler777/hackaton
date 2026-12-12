"""Рокировка перед пилотом (docs/domain.md → RoleSwap): entrepreneur answers as the developer,
developer answers as the business owner; both must pass before POST /pilots."""

from typing import Annotated

from fastapi import APIRouter, Body, Response
from sqlalchemy import select

from app.api import examples as EX
from app import models as m
from app.api.deps import CurrentUser, Entrepreneur, Session, owned_task
from app.core.errors import conflict, forbidden, not_found
from app.schemas import convert
from app.schemas.models import RoleSwap, RoleSwapCreate, RoleSwapSubmit
from app.services import keys as key_rules
from app.services.ai import TaskText, get_ai
from app.services.notifications import notify, notify_developer

router = APIRouter()


async def _profile_id(session, user: m.User) -> str | None:
    res = await session.execute(select(m.DeveloperProfile.id).where(m.DeveloperProfile.user_id == user.id))
    return res.scalars().first()


async def _visible_swap(session, swap_id: str, user: m.User) -> m.RoleSwap:
    swap = await session.get(m.RoleSwap, swap_id)
    if swap is None:
        raise not_found("role_swap_not_found")
    if swap.entrepreneur_id != user.id and swap.developer_id != await _profile_id(session, user):
        raise forbidden("not_role_swap_participant")
    return swap


@router.post("/role-swaps", response_model=RoleSwap, status_code=201)
async def create_swap(body: Annotated[RoleSwapCreate, Body(openapi_examples=EX.ROLE_SWAP_CREATE)], user: Entrepreneur, session: Session, response: Response):
    task = await owned_task(session, body.taskId, user)
    if not task.is_open:
        raise conflict("task_not_open", f"Рокировка возможна по опубликованной задаче (сейчас {task.status}).")
    if await session.get(m.DeveloperProfile, body.developerId) is None:
        raise not_found("developer_not_found")
    await key_rules.ensure_not_locked_for(session, task, body.developerId)

    existing = await session.execute(
        select(m.RoleSwap).where(
            m.RoleSwap.task_id == task.id,
            m.RoleSwap.developer_id == body.developerId,
            m.RoleSwap.status.in_(("pending", "passed")),
        )
    )
    swap = existing.scalars().first()
    if swap:
        response.status_code = 200
        return convert.role_swap(swap)

    swap = m.RoleSwap(task_id=task.id, developer_id=body.developerId, entrepreneur_id=user.id, status="pending")
    session.add(swap)
    await session.flush()
    await notify_developer(
        session,
        body.developerId,
        "role_swap_pending",
        f"Заказчик зовёт вас на рокировку по задаче «{task.title}»: ответьте как владелец бизнеса.",
    )
    return convert.role_swap(swap)


@router.get("/role-swaps/{id}", response_model=RoleSwap)
async def get_swap(id: str, user: CurrentUser, session: Session):
    return convert.role_swap(await _visible_swap(session, id, user))


@router.post("/role-swaps/{id}/submit", response_model=RoleSwap)
async def submit_swap(id: str, body: Annotated[RoleSwapSubmit, Body(openapi_examples=EX.ROLE_SWAP_SUBMIT)], user: CurrentUser, session: Session):
    swap = await _visible_swap(session, id, user)
    if swap.status != "pending":
        raise conflict("role_swap_closed", f"Рокировка уже завершена: {swap.status}.")

    if body.asRole == "entrepreneur_as_developer":
        if swap.entrepreneur_id != user.id:
            raise forbidden("role_mismatch", "Отвечать «как исполнитель» должен заказчик этой задачи.")
        swap.entrepreneur_answers = body.answers
    else:
        if swap.developer_id != await _profile_id(session, user):
            raise forbidden("role_mismatch", "Отвечать «как владелец бизнеса» должен приглашённый разработчик.")
        swap.developer_answers = body.answers

    if swap.entrepreneur_answers is not None and swap.developer_answers is not None:
        task = await session.get(m.Task, swap.task_id)
        ai = get_ai()
        text = TaskText.of(task)
        ent_ok, ent_note = await ai.role_swap_verdict(text, "entrepreneur_as_developer", swap.entrepreneur_answers)
        dev_ok, dev_note = await ai.role_swap_verdict(text, "developer_as_entrepreneur", swap.developer_answers)
        swap.status = "passed" if ent_ok and dev_ok else "failed"
        swap.verdict_note = f"Заказчик: {ent_note} Разработчик: {dev_note}"
        result = "пройдена — можно запускать пилот" if swap.status == "passed" else "не пройдена"
        await notify(session, swap.entrepreneur_id, "role_swap_result", f"Рокировка по «{task.title}» {result}. {ent_note}")
        await notify_developer(session, swap.developer_id, "role_swap_result", f"Рокировка по «{task.title}» {result}. {dev_note}")

    await session.flush()
    return convert.role_swap(swap)
