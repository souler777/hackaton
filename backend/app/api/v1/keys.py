from fastapi import APIRouter, Query
from sqlalchemy import select

from app import models as m
from app.api.deps import CurrentUser, Developer, Session, Sweeps
from app.core import clock
from app.core.errors import conflict, forbidden, not_found
from app.schemas import convert
from app.schemas.models import Key
from app.services import keys as rules

router = APIRouter(dependencies=[Sweeps])


async def _profile_id(session, user: m.User) -> str | None:
    res = await session.execute(select(m.DeveloperProfile.id).where(m.DeveloperProfile.user_id == user.id))
    return res.scalars().first()


@router.get("/keys", response_model=list[Key])
async def list_keys(user: CurrentUser, session: Session, mine: bool = Query(False)):
    """mine=true → all my keys incl. history (revoked/expired); otherwise all active keys (lock map)."""
    if mine:
        dev_id = await _profile_id(session, user)
        q = select(m.Key).where(m.Key.holder_developer_id == dev_id)
    else:
        q = select(m.Key).where(m.Key.revoked.is_(False), m.Key.expires_at > clock.now())
    res = await session.execute(q.order_by(m.Key.granted_at.desc()))
    return [convert.key(k) for k in res.scalars()]


@router.get("/keys/me", response_model=list[Key])
async def my_keys(profile: Developer, session: Session):
    res = await session.execute(
        select(m.Key)
        .where(m.Key.holder_developer_id == profile.id, m.Key.revoked.is_(False), m.Key.expires_at > clock.now())
        .order_by(m.Key.expires_at)
    )
    return [convert.key(k) for k in res.scalars()]


@router.get("/keys/by-pain", response_model=Key | None)
async def by_pain(painId: str, industry: str, _: CurrentUser, session: Session):
    key = await rules.active_key_for_pain(session, painId, industry)
    return convert.key(key) if key else None


async def _own_key(session, key_id: str, profile: m.DeveloperProfile) -> m.Key:
    key = await session.get(m.Key, key_id)
    if key is None:
        raise not_found("key_not_found")
    if key.holder_developer_id != profile.id:
        raise forbidden("not_key_holder", "Ключ нельзя передать или использовать за другого.")
    return key


@router.post("/keys/{id}/touch", response_model=Key)
async def touch(id: str, profile: Developer, session: Session):
    key = await _own_key(session, id, profile)
    if not key.is_active:
        raise conflict("key_inactive", "Ключ уже не активен.")
    rules.touch(key)
    await session.flush()
    return convert.key(key)


@router.post("/keys/{id}/revoke", response_model=Key)
async def revoke(id: str, profile: Developer, session: Session):
    key = await _own_key(session, id, profile)
    await rules.revoke(session, key, "manual")
    return convert.key(key)
