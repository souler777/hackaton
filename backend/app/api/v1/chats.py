"""Chat between the entrepreneur and the developer: opened when the entrepreneur likes the pilot."""

from typing import Annotated

from fastapi import APIRouter, Body, Query, Response
from sqlalchemy import or_, select

from app.api import examples as EX
from app import models as m
from app.api.deps import CurrentUser, Entrepreneur, Session
from app.core.errors import forbidden, not_found
from app.schemas.models import Chat, ChatCreate, ChatMessage, ChatMessageCreate
from app.services import chats as svc

router = APIRouter()


@router.post("/chats", response_model=Chat, status_code=201)
async def open_chat(
    body: Annotated[ChatCreate, Body(openapi_examples=EX.CHAT_CREATE)], user: Entrepreneur, session: Session, response: Response
):
    """Entrepreneur opens a chat with the pilot's developer. Idempotent: an existing chat comes back with 200."""
    pilot = await session.get(m.Pilot, body.pilotId)
    if pilot is None:
        raise not_found("pilot_not_found")
    task = await session.get(m.Task, pilot.task_id)
    if task.entrepreneur_id != user.id:
        raise forbidden("not_task_owner", "Открыть чат может только заказчик этого пилота.")
    chat, created = await svc.open_for_pilot(session, pilot, task, opened_by="entrepreneur")
    if not created:
        response.status_code = 200
    return await svc.chat_out(session, chat, "entrepreneur", user)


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
    return [svc.message_out(msg, user) for msg in items]


@router.post("/chats/{id}/messages", response_model=ChatMessage, status_code=201)
async def send_message(
    id: str, body: Annotated[ChatMessageCreate, Body(openapi_examples=EX.CHAT_MESSAGE)], user: CurrentUser, session: Session
):
    chat, role = await svc.get_chat(session, id, user)
    msg = await svc.send(session, chat, role, user, body.text)
    return svc.message_out(msg, user)


@router.post("/chats/{id}/read", status_code=204, response_class=Response)
async def mark_read(id: str, user: CurrentUser, session: Session):
    chat, role = await svc.get_chat(session, id, user)
    svc.mark_read(chat, role)
    return Response(status_code=204)
