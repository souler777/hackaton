"""Chat between the entrepreneur and the developer about a task (instead of the role swap)."""

from typing import Annotated

from fastapi import APIRouter, Body, File, Form, Query, Response, UploadFile
from sqlalchemy import or_, select

from app.api import examples as EX
from app import models as m
from app.api.deps import CurrentUser, Session
from app.core.errors import ApiError, conflict, forbidden, not_found
from app.schemas.models import Chat, ChatCreate, ChatMessage, ChatMessageCreate
from app.services import chats as svc
from app.services import files as file_store
from app.services import keys as key_rules

router = APIRouter()


@router.post("/chats", response_model=Chat, status_code=201, responses={200: {"description": "Чат уже был — он и вернётся"}})
async def open_chat(
    body: Annotated[ChatCreate, Body(openapi_examples=EX.CHAT_CREATE)], user: CurrentUser, session: Session, response: Response
):
    """Open (or get) the chat about a task.

    - entrepreneur: `taskId` + `developerId` (from the matches list) or `pilotId`;
    - developer: `taskId` of an open order — a reply to the order.
    Idempotent: an existing chat comes back with 200.
    """
    if body.pilotId:
        pilot = await session.get(m.Pilot, body.pilotId)
        if pilot is None:
            raise not_found("pilot_not_found")
        task = await session.get(m.Task, pilot.task_id)
        if task.entrepreneur_id != user.id:
            raise forbidden("not_task_owner", "Открыть чат по работе может только заказчик.")
        chat, created = await svc.open_for_pilot(session, pilot, task, opened_by="entrepreneur")
        role = "entrepreneur"
    else:
        if not body.taskId:
            raise ApiError(422, "validation_error", {"message": "Нужен taskId (и developerId для заказчика) или pilotId."})
        task = await session.get(m.Task, body.taskId)
        if task is None:
            raise not_found("task_not_found")
        if user.role == "entrepreneur":
            if task.entrepreneur_id != user.id:
                raise forbidden("not_task_owner", "Это не ваша задача.")
            if not body.developerId or await session.get(m.DeveloperProfile, body.developerId) is None:
                raise not_found("developer_not_found")
            developer_id, role = body.developerId, "entrepreneur"
        elif user.role == "developer":
            developer_id = await svc.developer_profile_id(session, user)
            if developer_id is None:
                raise not_found("developer_profile_not_found")
            role = "developer"
        else:
            raise forbidden("role_required", "Сначала выберите роль.")
        existing = (
            await session.execute(select(m.Chat).where(m.Chat.task_id == task.id, m.Chat.developer_id == developer_id))
        ).scalars().first()
        if existing is None:
            if not task.is_open:
                raise conflict("task_not_open", "Задача закрыта или ещё не опубликована — написать по ней нельзя.")
            await key_rules.ensure_not_locked_for(session, task, developer_id)
        chat, created = await svc.open_for_task(session, task, developer_id, role)
    if not created:
        response.status_code = 200
    return await svc.chat_out(session, chat, role, user)


@router.get("/chats", response_model=list[Chat])
async def my_chats(user: CurrentUser, session: Session):
    """My chats (as entrepreneur or developer), most recent activity first."""
    dev_id = await svc.developer_profile_id(session, user)
    cond = m.Chat.entrepreneur_id == user.id
    if dev_id:
        cond = or_(cond, m.Chat.developer_id == dev_id)
    res = await session.execute(select(m.Chat).where(cond).order_by(m.Chat.last_message_at.desc(), m.Chat.created_at.desc()))
    out = []
    for chat in res.scalars():
        out.append(await svc.chat_out(session, chat, "entrepreneur" if chat.entrepreneur_id == user.id else "developer", user))
    return out


@router.get("/chats/{id}", response_model=Chat)
async def get_chat(id: str, user: CurrentUser, session: Session):
    chat, role = await svc.get_chat(session, id, user)
    return await svc.chat_out(session, chat, role, user)


@router.get("/chats/{id}/messages", response_model=list[ChatMessage])
async def list_messages(
    id: str,
    user: CurrentUser,
    session: Session,
    after: str | None = Query(None, description="id последнего полученного сообщения — вернутся только новые (для опроса)"),
    limit: int = Query(50, ge=1, le=100),
    markRead: bool = Query(False, description="Сразу отметить чат прочитанным"),
):
    """Without `after` — the latest `limit` messages (oldest first); with `after` — only newer ones."""
    chat, role = await svc.get_chat(session, id, user)
    items = await svc.messages(session, chat, after, limit)
    if markRead:
        svc.mark_read(chat, role)
    return await svc.messages_out(session, items, user)


@router.post("/chats/{id}/messages", response_model=ChatMessage, status_code=201)
async def send_message(
    id: str, body: Annotated[ChatMessageCreate, Body(openapi_examples=EX.CHAT_MESSAGE)], user: CurrentUser, session: Session
):
    chat, role = await svc.get_chat(session, id, user)
    msg = await svc.send(session, chat, role, user, body.text)
    return svc.message_out(msg, user)


@router.post("/chats/{id}/files", response_model=ChatMessage, status_code=201)
async def send_file(
    id: str,
    user: CurrentUser,
    session: Session,
    file: UploadFile = File(..., description="Любой файл до FILE_MAX_MB (по умолчанию 50 МБ)"),
    text: str = Form("", max_length=4000, description="Подпись к файлу"),
):
    """Send a file in the chat. The other side downloads it through GET /files/{id}."""
    chat, role = await svc.get_chat(session, id, user)
    stored = await file_store.save(session, file, user, chat_id=chat.id)
    msg = await svc.send(session, chat, role, user, text, stored)
    return svc.message_out(msg, user, stored)


@router.post("/chats/{id}/read", status_code=204, response_class=Response)
async def mark_read(id: str, user: CurrentUser, session: Session):
    chat, role = await svc.get_chat(session, id, user)
    svc.mark_read(chat, role)
    return Response(status_code=204)
