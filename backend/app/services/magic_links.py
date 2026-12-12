"""Magic link registration / sign-in.

1. POST /auth/magic-link {email}: a one-time link is emailed (valid MAGIC_LINK_TTL_MINUTES).
   The same answer is returned whether the email is known or not, so emails cannot be probed.
2. The user opens the link → the frontend page MAGIC_LINK_URL?token=... calls
   POST /auth/magic-link/verify {token}: a new email becomes an account without a password
   (role = null → the frontend shows the account-type choice), a known email simply signs in.
"""

import hashlib
import html
import secrets
from datetime import timedelta
from urllib.parse import urlencode

from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app import models as m
from app.core import clock
from app.core.config import get_settings
from app.core.errors import ApiError
from app.services import mailer


def _hash(token: str) -> str:
    return hashlib.sha256(token.encode("ascii")).hexdigest()


def build_url(token: str) -> str:
    base = get_settings().MAGIC_LINK_URL
    return f"{base}{'&' if '?' in base else '?'}{urlencode({'token': token})}"


async def request_link(session: AsyncSession, email: str, display_name: str | None) -> dict:
    s = get_settings()
    email = email.lower()
    now = clock.now()

    sent_last_hour = (
        await session.execute(
            select(func.count(m.MagicLink.id)).where(
                m.MagicLink.email == email, m.MagicLink.created_at > now - timedelta(hours=1)
            )
        )
    ).scalar_one()
    if sent_last_hour >= s.MAGIC_LINK_PER_HOUR:
        raise ApiError(429, "too_many_requests", "Слишком много писем на этот адрес. Попробуйте через час.")

    # Only the newest link works.
    await session.execute(
        update(m.MagicLink)
        .where(m.MagicLink.email == email, m.MagicLink.used_at.is_(None), m.MagicLink.superseded_at.is_(None))
        .values(superseded_at=now)
    )
    token = secrets.token_urlsafe(32)
    session.add(
        m.MagicLink(
            email=email,
            token_hash=_hash(token),
            display_name=(display_name or "").strip() or None,
            expires_at=now + timedelta(minutes=s.MAGIC_LINK_TTL_MINUTES),
        )
    )
    await session.flush()

    url = build_url(token)
    result: dict = {"sent": True, "expiresInMinutes": s.MAGIC_LINK_TTL_MINUTES}
    if mailer.configured():
        try:
            await mailer.send(email, *_letter(url, token, s.MAGIC_LINK_TTL_MINUTES))
        except mailer.MailError:
            raise ApiError(502, "email_send_failed", "Не удалось отправить письмо. Попробуйте позже.")
    elif s.MAGIC_LINK_DEV_RETURN:
        # Testing mode without SMTP: hand the link back so the flow can be tried in Swagger.
        result["devLink"] = url
    else:
        raise ApiError(503, "email_not_configured", "Отправка писем не настроена на сервере.")
    return result


async def verify(session: AsyncSession, token: str) -> tuple[m.User, bool]:
    """Returns (user, created). Raises 400 with magic_link_invalid / _used / _expired."""
    link = (
        await session.execute(select(m.MagicLink).where(m.MagicLink.token_hash == _hash(token)))
    ).scalars().first()
    if link is None or link.superseded_at is not None:
        raise ApiError(400, "magic_link_invalid", "Ссылка недействительна. Запросите новую.")
    if link.used_at is not None:
        raise ApiError(400, "magic_link_used", "Ссылка уже использована. Запросите новую.")
    if link.expires_at <= clock.now():
        raise ApiError(400, "magic_link_expired", "Срок ссылки истёк. Запросите новую.")

    link.used_at = clock.now()
    user = (await session.execute(select(m.User).where(m.User.email == link.email))).scalars().first()
    created = user is None
    if created:
        user = m.User(
            email=link.email,
            password_hash=None,
            display_name=link.display_name or link.email.split("@")[0],
        )
        session.add(user)
    await session.flush()
    return user, created


def _letter(url: str, token: str, ttl: int) -> tuple[str, str, str]:
    """The letter carries the link and the bare code: the code goes to POST /auth/magic-link/verify (e.g. in Swagger)."""
    subject = "Вход в Сплав"
    text = (
        "Здравствуйте!\n\n"
        f"Чтобы продолжить регистрацию или войти, откройте ссылку (действует {ttl} минут):\n{url}\n\n"
        f"Код подтверждения: {token}\n\n"
        "Если вы не запрашивали письмо, просто проигнорируйте его."
    )
    safe = html.escape(url, quote=True)
    safe_token = html.escape(token)
    body = f"""<div style="font-family:Arial,sans-serif;max-width:480px;margin:0 auto;color:#111">
<h2 style="margin:0 0 16px">Вход в Сплав</h2>
<p>Нажмите кнопку, чтобы продолжить регистрацию или войти. Ссылка действует {ttl} минут и работает один раз.</p>
<p style="margin:24px 0"><a href="{safe}" style="background:#111;color:#fff;padding:12px 20px;text-decoration:none;border-radius:6px">Продолжить</a></p>
<p style="color:#666;font-size:13px">Если кнопка не работает, скопируйте ссылку:<br>{safe}</p>
<p style="color:#666;font-size:13px">Код подтверждения:<br><code style="font-size:14px;color:#111;user-select:all">{safe_token}</code></p>
<p style="color:#666;font-size:13px">Если вы не запрашивали письмо, просто проигнорируйте его.</p>
</div>"""
    return subject, text, body
