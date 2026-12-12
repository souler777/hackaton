"""Notification types (docs/api.md): task_expiring, silence_warning, key_afk_warning, key_revoked,
pilot_awaiting_confirm, role_swap_pending, plus pilot/key lifecycle events below."""

from sqlalchemy.ext.asyncio import AsyncSession

from app import models as m


async def notify(session: AsyncSession, user_id: str, type_: str, text: str) -> m.Notification:
    n = m.Notification(user_id=user_id, type=type_, text=text)
    session.add(n)
    await session.flush()
    return n


async def notify_developer(session: AsyncSession, developer_id: str, type_: str, text: str) -> None:
    profile = await session.get(m.DeveloperProfile, developer_id)
    if profile:
        await notify(session, profile.user_id, type_, text)
