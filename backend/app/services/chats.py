"""Chat between the entrepreneur and the developer about one task (replaces the role swap).

Opened by the entrepreneur from the matches list, by the developer from an open order, or automatically
when a pilot starts / is confirmed. One chat per (task, developer); only the two participants can read
or write. Clients poll new messages with a cursor (`after`).
"""

from __future__ import annotations

from datetime import timedelta

from sqlalchemy import and_, func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app import models as m
from app.core import clock
from app.core.errors import ApiError, conflict, forbidden, not_found
from app.schemas import models as s
from app.services.notifications import notify

OPENABLE = ("active", "awaiting_confirm", "confirmed")
RATE_PER_MINUTE = 30


async def open_for_pilot(session: AsyncSession, pilot: m.Pilot, task: m.Task, opened_by: str) -> tuple[m.Chat, bool]:
    """Returns (chat, created). Idempotent: the existing chat for this task and developer is reused."""
    if pilot.status not in OPENABLE:
        raise conflict("pilot_not_chattable", f"Чат открывается по активной или подтверждённой работе (сейчас {pilot.status}).")
    existing = (
        await session.execute(select(m.Chat).where(m.Chat.task_id == task.id, m.Chat.developer_id == pilot.developer_id))
    ).scalars().first()
    if existing:
        if existing.pilot_id != pilot.id:
            existing.pilot_id = pilot.id
        return existing, False

    chat = m.Chat(task_id=task.id, pilot_id=pilot.id, entrepreneur_id=task.entrepreneur_id, developer_id=pilot.developer_id)
    session.add(chat)
    try:
        async with session.begin_nested():
            await session.flush()
    except IntegrityError:  # opened concurrently
        chat = (
            await session.execute(select(m.Chat).where(m.Chat.task_id == task.id, m.Chat.developer_id == pilot.developer_id))
        ).scalars().one()
        return chat, False

    text = (
        f"Заказчик подтвердил результат работы «{task.title}»."
        if opened_by == "confirm"
        else f"Заказчик открыл чат по работе «{task.title}»."
    )
    await add_message(session, chat, None, "system", text)
    profile = await session.get(m.DeveloperProfile, pilot.developer_id)
    if profile:
        await notify(session, profile.user_id, "chat_opened", f"{text} Можно обсудить следующие шаги.")
    return chat, True


async def open_for_task(
    session: AsyncSession, task: m.Task, developer_id: str, opened_by: str, first_text: str | None = None
) -> tuple[m.Chat, bool]:
    """Chat about a task before any pilot. opened_by: entrepreneur | developer."""
    existing = (
        await session.execute(select(m.Chat).where(m.Chat.task_id == task.id, m.Chat.developer_id == developer_id))
    ).scalars().first()
    if existing:
        return existing, False
    chat = m.Chat(task_id=task.id, pilot_id=None, entrepreneur_id=task.entrepreneur_id, developer_id=developer_id)
    session.add(chat)
    try:
        async with session.begin_nested():
            await session.flush()
    except IntegrityError:
        chat = (
            await session.execute(select(m.Chat).where(m.Chat.task_id == task.id, m.Chat.developer_id == developer_id))
        ).scalars().one()
        return chat, False

    profile = await session.get(m.DeveloperProfile, developer_id)
    if opened_by == "entrepreneur":
        text = f"Заказчик открыл чат по задаче «{task.title}»."
        if profile:
            await notify(session, profile.user_id, "chat_opened", f"{text} Обсудите детали и сроки.")
    else:
        who = profile.name if profile else "Разработчик"
        text = f"{who} откликнулся на задачу «{task.title}»."
        await notify(session, task.entrepreneur_id, "chat_opened", f"{text} Ответьте в чате.")
    await add_message(session, chat, None, "system", text)
    return chat, True


async def system_note(session: AsyncSession, task: m.Task, developer_id: str, text: str, pilot: m.Pilot | None = None) -> None:
    """A status line in the chat of this task and developer (opened if missing)."""
    chat = (
        await session.execute(select(m.Chat).where(m.Chat.task_id == task.id, m.Chat.developer_id == developer_id))
    ).scalars().first()
    if chat is None:
        chat = m.Chat(task_id=task.id, entrepreneur_id=task.entrepreneur_id, developer_id=developer_id)
        session.add(chat)
        await session.flush()
    if pilot is not None:
        chat.pilot_id = pilot.id
    await add_message(session, chat, None, "system", text)


async def add_message(
    session: AsyncSession, chat: m.Chat, sender: m.User | None, role: str, text: str, file_id: str | None = None
) -> m.ChatMessage:
    now = clock.now()
    msg = m.ChatMessage(
        chat_id=chat.id, sender_user_id=sender.id if sender else None, sender_role=role, text=text, created_at=now, file_id=file_id
    )
    session.add(msg)
    chat.last_message_at = now
    if role == "entrepreneur":
        chat.entrepreneur_read_at = now
    elif role == "developer":
        chat.developer_read_at = now
    await session.flush()
    return msg


async def developer_profile_id(session: AsyncSession, user: m.User) -> str | None:
    return (
        await session.execute(select(m.DeveloperProfile.id).where(m.DeveloperProfile.user_id == user.id))
    ).scalars().first()


async def role_in(session: AsyncSession, chat: m.Chat, user: m.User) -> str:
    if chat.entrepreneur_id == user.id:
        return "entrepreneur"
    if chat.developer_id == await developer_profile_id(session, user):
        return "developer"
    raise forbidden("not_chat_participant", "Это чужой чат.")


async def get_chat(session: AsyncSession, chat_id: str, user: m.User) -> tuple[m.Chat, str]:
    chat = await session.get(m.Chat, chat_id)
    if chat is None:
        raise not_found("chat_not_found")
    return chat, await role_in(session, chat, user)


async def send(
    session: AsyncSession, chat: m.Chat, role: str, user: m.User, text: str, file: m.StoredFile | None = None
) -> m.ChatMessage:
    text = text.strip()
    if not text and file is None:
        raise ApiError(422, "empty_message", "Пустое сообщение.")
    recent = (
        await session.execute(
            select(func.count(m.ChatMessage.id)).where(
                m.ChatMessage.sender_user_id == user.id, m.ChatMessage.created_at > clock.now() - timedelta(minutes=1)
            )
        )
    ).scalar_one()
    if recent >= RATE_PER_MINUTE:
        raise ApiError(429, "too_many_requests", "Слишком много сообщений. Подождите минуту.")

    other_read_at = chat.developer_read_at if role == "entrepreneur" else chat.entrepreneur_read_at
    # Burst = the recipient still has unread messages from this sender (system messages do not count).
    other_had_unread = await _has_unread_from(session, chat, role, other_read_at)
    msg = await add_message(session, chat, user, role, text, file.id if file else None)

    # One notification per burst: only when the recipient had nothing unread in this chat.
    if not other_had_unread:
        task = await session.get(m.Task, chat.task_id)
        if role == "entrepreneur":
            profile = await session.get(m.DeveloperProfile, chat.developer_id)
            recipient = profile.user_id if profile else None
        else:
            recipient = chat.entrepreneur_id
        if recipient:
            body = text or (f"файл «{file.name}»" if file else "")
            preview = body if len(body) <= 80 else body[:77] + "…"
            await notify(session, recipient, "chat_message", f"Новое сообщение по «{task.title if task else 'задаче'}»: {preview}")
    return msg


async def _has_unread_from(session: AsyncSession, chat: m.Chat, sender_role: str, read_at) -> bool:
    q = select(m.ChatMessage.id).where(m.ChatMessage.chat_id == chat.id, m.ChatMessage.sender_role == sender_role)
    if read_at is not None:
        q = q.where(m.ChatMessage.created_at > read_at)
    return (await session.execute(q.limit(1))).scalars().first() is not None


async def unread_count(session: AsyncSession, chat: m.Chat, role: str) -> int:
    read_at = chat.entrepreneur_read_at if role == "entrepreneur" else chat.developer_read_at
    q = select(func.count(m.ChatMessage.id)).where(m.ChatMessage.chat_id == chat.id, m.ChatMessage.sender_role != role)
    if read_at is not None:
        q = q.where(m.ChatMessage.created_at > read_at)
    return (await session.execute(q)).scalar_one()


def mark_read(chat: m.Chat, role: str) -> None:
    now = clock.now()
    if role == "entrepreneur":
        chat.entrepreneur_read_at = now
    else:
        chat.developer_read_at = now


async def messages(session: AsyncSession, chat: m.Chat, after_id: str | None, limit: int) -> list[m.ChatMessage]:
    q = select(m.ChatMessage).where(m.ChatMessage.chat_id == chat.id)
    if after_id:
        cursor = await session.get(m.ChatMessage, after_id)
        if cursor is None or cursor.chat_id != chat.id:
            raise ApiError(400, "bad_cursor", "Неизвестный параметр after.")
        q = q.where(
            or_(
                m.ChatMessage.created_at > cursor.created_at,
                and_(m.ChatMessage.created_at == cursor.created_at, m.ChatMessage.id > cursor.id),
            )
        )
        q = q.order_by(m.ChatMessage.created_at, m.ChatMessage.id).limit(limit)
        return list((await session.execute(q)).scalars())
    # No cursor: the latest `limit` messages, oldest first.
    q = q.order_by(m.ChatMessage.created_at.desc(), m.ChatMessage.id.desc()).limit(limit)
    return list(reversed(list((await session.execute(q)).scalars())))


def message_out(msg: m.ChatMessage, me: m.User, f: m.StoredFile | None = None) -> s.ChatMessage:
    from app.services.files import out

    return s.ChatMessage(
        id=msg.id,
        chatId=msg.chat_id,
        senderRole=msg.sender_role,
        senderUserId=msg.sender_user_id,
        text=msg.text,
        createdAt=msg.created_at,
        mine=msg.sender_user_id == me.id,
        file=out(f),
    )


async def messages_out(session: AsyncSession, msgs: list[m.ChatMessage], me: m.User) -> list[s.ChatMessage]:
    ids = {x.file_id for x in msgs if x.file_id}
    by_id = {}
    if ids:
        by_id = {f.id: f for f in (await session.execute(select(m.StoredFile).where(m.StoredFile.id.in_(ids)))).scalars()}
    return [message_out(x, me, by_id.get(x.file_id)) for x in msgs]


async def chat_out(session: AsyncSession, chat: m.Chat, role: str, me: m.User) -> s.Chat:
    task = await session.get(m.Task, chat.task_id)
    ent = await session.get(m.User, chat.entrepreneur_id)
    dev = await session.get(m.DeveloperProfile, chat.developer_id)
    last = (
        await session.execute(
            select(m.ChatMessage).where(m.ChatMessage.chat_id == chat.id).order_by(m.ChatMessage.created_at.desc(), m.ChatMessage.id.desc()).limit(1)
        )
    ).scalars().first()
    pilot = await session.get(m.Pilot, chat.pilot_id) if chat.pilot_id else None
    return s.Chat(
        id=chat.id,
        taskId=chat.task_id,
        taskTitle=task.title if task else "",
        pilotId=chat.pilot_id,
        taskStatus=task.status if task else None,
        pilotStatus=pilot.status if pilot else None,
        entrepreneur=s.ChatParticipant(id=ent.id, userId=ent.id, name=ent.display_name),
        developer=s.ChatParticipant(id=dev.id, userId=dev.user_id, name=dev.name),
        myRole=role,
        lastMessage=(await messages_out(session, [last], me))[0] if last else None,
        unreadCount=await unread_count(session, chat, role),
        createdAt=chat.created_at,
    )
