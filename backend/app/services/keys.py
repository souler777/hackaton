"""Pain key rules (docs/domain.md → Key, docs/product.md → «Ключ на боль»).

- one active key per (painId, industry);
- TTL KEY_TTL_DAYS (14) from grantedAt;
- cannot be bought, sold or transferred: only `grant_for_confirmed_pilot` creates keys;
- no touch on exclusive orders for KEY_AFK_DAYS (5) → warning, then revoke after KEY_AFK_GRACE_DAYS;
- failed KPI / expiry / AFK → revoke.
The decision to grant is never delegated to the AI.
"""

from datetime import timedelta

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app import models as m
from app.core import clock
from app.core.config import get_settings
from app.core.errors import conflict
from app.services import text as tx
from app.services.notifications import notify_developer

REVOKE_TEXT = {
    "expired": "истёк срок",
    "afk": "нет активности по эксклюзивным заказам",
    "kpi_failed": "пилот по этой боли не подтверждён",
    "manual": "отозван держателем",
}


async def active_key_for_pain(session: AsyncSession, pain_id: str | None, industry: str) -> m.Key | None:
    if not pain_id:
        return None
    res = await session.execute(
        select(m.Key).where(
            m.Key.pain_id == pain_id,
            m.Key.industry == tx.normalize_industry(industry),
            m.Key.revoked.is_(False),
            m.Key.expires_at > clock.now(),
        )
    )
    return res.scalars().first()


async def active_keys_index(session: AsyncSession) -> dict[tuple[str, str], m.Key]:
    res = await session.execute(
        select(m.Key).where(m.Key.revoked.is_(False), m.Key.expires_at > clock.now())
    )
    return {(k.pain_id, k.industry): k for k in res.scalars()}


def access_for(key: m.Key | None, developer_id: str | None) -> str:
    if key is None:
        return "open"
    return "exclusive-you" if key.holder_developer_id == developer_id else "locked-by-other"


async def ensure_not_locked_for(session: AsyncSession, task: m.Task, developer_id: str) -> None:
    key = await active_key_for_pain(session, task.pain_id, task.industry)
    if key and key.holder_developer_id != developer_id:
        raise conflict("pain_locked", {"keyId": key.id, "holderDeveloperId": key.holder_developer_id})


async def grant_for_confirmed_pilot(session: AsyncSession, pilot: m.Pilot, task: m.Task) -> m.Key | None:
    """Called inside confirm. Returns the new key, or None when key conditions are not met.

    Conditions (pilot is confirmed regardless):
      * someone else's active key on (painId, industry) → 409 pain_locked (nothing is changed);
      * the same developer already holds the active key → no second key (no stacking/extension);
      * KPI has no number → effect is not verifiable → no key.
    """
    s = get_settings()
    existing = await active_key_for_pain(session, task.pain_id, task.industry)
    if existing and existing.holder_developer_id != pilot.developer_id:
        raise conflict("pain_locked", {"keyId": existing.id, "holderDeveloperId": existing.holder_developer_id})
    if existing or not task.pain_id or not tx.has_number(pilot.kpi):
        return None

    now = clock.now()
    # An expired key that the sweep has not closed yet still occupies the unique index.
    stale = await session.execute(
        select(m.Key).where(
            m.Key.pain_id == task.pain_id,
            m.Key.industry == tx.normalize_industry(task.industry),
            m.Key.revoked.is_(False),
            m.Key.expires_at <= now,
        )
    )
    for old in stale.scalars().all():
        await revoke(session, old, "expired")

    key = m.Key(
        pain_id=task.pain_id,
        pain_label=(task.pain or task.title)[:1000],
        industry=tx.normalize_industry(task.industry),
        holder_developer_id=pilot.developer_id,
        pilot_id=pilot.id,
        granted_at=now,
        expires_at=now + timedelta(days=s.KEY_TTL_DAYS),
        confirmed_effect=pilot.kpi,
        last_order_touch_at=now,
    )
    session.add(key)
    try:
        async with session.begin_nested():
            await session.flush()
    except IntegrityError:
        # Lost a race against another confirm on the same pain.
        raise conflict("pain_locked")
    await notify_developer(
        session,
        pilot.developer_id,
        "key_granted",
        f"Ключ на задачу «{key.pain_label}» выдан на {s.KEY_TTL_DAYS} дней. Похожие заказы теперь видите только вы.",
    )
    return key


async def revoke(session: AsyncSession, key: m.Key, reason: str) -> m.Key:
    if key.revoked:
        return key
    key.revoked = True
    key.revoked_at = clock.now()
    key.revoked_reason = reason
    await session.flush()
    await notify_developer(
        session,
        key.holder_developer_id,
        "key_revoked",
        f"Ключ на задачу «{key.pain_label}» отозван: {REVOKE_TEXT.get(reason, reason)}.",
    )
    return key


async def revoke_for_failed_pilot(session: AsyncSession, pilot: m.Pilot, task: m.Task) -> None:
    key = await active_key_for_pain(session, task.pain_id, task.industry)
    if key and key.holder_developer_id == pilot.developer_id:
        await revoke(session, key, "kpi_failed")


def touch(key: m.Key) -> m.Key:
    key.last_order_touch_at = clock.now()
    key.afk_warned_at = None
    return key


async def sweep(session: AsyncSession) -> None:
    """Expire keys past TTL; warn, then revoke AFK holders."""
    s = get_settings()
    now = clock.now()
    res = await session.execute(select(m.Key).where(m.Key.revoked.is_(False)))
    for key in res.scalars().all():
        if key.expires_at <= now:
            await revoke(session, key, "expired")
            continue
        idle = now - (key.last_order_touch_at or key.granted_at)
        if idle >= timedelta(days=s.KEY_AFK_DAYS + s.KEY_AFK_GRACE_DAYS) and key.afk_warned_at:
            await revoke(session, key, "afk")
        elif idle >= timedelta(days=s.KEY_AFK_DAYS) and not key.afk_warned_at:
            key.afk_warned_at = now
            await notify_developer(
                session,
                key.holder_developer_id,
                "key_afk_warning",
                f"Вы {s.KEY_AFK_DAYS} дней не открывали заказы по ключу «{key.pain_label}». "
                f"Без активности ключ будет отозван через {s.KEY_AFK_GRACE_DAYS} дн.",
            )
