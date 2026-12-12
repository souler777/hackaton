from typing import Annotated

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app import models as m
from app.core.errors import ApiError, forbidden, not_found
from app.core.security import decode_token
from app.db.session import get_session
from app.services import keys as key_rules
from app.services import tasks as task_rules

bearer = HTTPBearer(auto_error=False, description="JWT access token from /auth/login")

Session = Annotated[AsyncSession, Depends(get_session)]


async def optional_user(
    session: Session, creds: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)]
) -> m.User | None:
    if creds is None:
        return None
    user_id = decode_token(creds.credentials, "access")
    if not user_id:
        raise ApiError(401, "invalid_token", "Токен недействителен или истёк.")
    user = await session.get(m.User, user_id)
    if not user:
        raise ApiError(401, "invalid_token", "Пользователь не найден.")
    return user


async def current_user(user: Annotated[m.User | None, Depends(optional_user)]) -> m.User:
    if user is None:
        raise ApiError(401, "not_authenticated", "Нужен заголовок Authorization: Bearer <token>.")
    return user


CurrentUser = Annotated[m.User, Depends(current_user)]
OptionalUser = Annotated[m.User | None, Depends(optional_user)]


async def entrepreneur(user: CurrentUser) -> m.User:
    if user.role != "entrepreneur":
        raise forbidden("role_required", "Доступно только предпринимателю.")
    return user


async def developer_profile(user: CurrentUser, session: Session) -> m.DeveloperProfile:
    if user.role != "developer":
        raise forbidden("role_required", "Доступно только разработчику.")
    res = await session.execute(
        select(m.DeveloperProfile)
        .where(m.DeveloperProfile.user_id == user.id)
        .options(selectinload(m.DeveloperProfile.proofs), selectinload(m.DeveloperProfile.categories))
    )
    profile = res.scalars().first()
    if profile is None:
        raise not_found("developer_profile_not_found")
    return profile


Entrepreneur = Annotated[m.User, Depends(entrepreneur)]
Developer = Annotated[m.DeveloperProfile, Depends(developer_profile)]


async def run_sweeps(session: Session) -> None:
    """Lazy lifecycle: task expiry/silence and key expiry/AFK are applied before reads that depend on them."""
    await task_rules.sweep(session)
    await key_rules.sweep(session)


Sweeps = Depends(run_sweeps)


async def owned_task(session: AsyncSession, task_id: str, user: m.User) -> m.Task:
    task = await session.get(m.Task, task_id)
    if task is None:
        raise not_found("task_not_found")
    if task.entrepreneur_id != user.id:
        raise forbidden("not_task_owner", "Это не ваша задача.")
    return task
