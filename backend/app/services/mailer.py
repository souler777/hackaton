"""Outgoing email over SMTP (stdlib smtplib in a worker thread). Not configured → `configured()` is False."""

import asyncio
import logging
import smtplib
import ssl
from email.message import EmailMessage
from email.utils import formataddr

from app.core.config import get_settings

log = logging.getLogger("app.mailer")


class MailError(Exception):
    pass


def configured() -> bool:
    s = get_settings()
    return bool(s.SMTP_HOST and s.SMTP_FROM)


def _send_sync(msg: EmailMessage) -> None:
    s = get_settings()
    context = ssl.create_default_context()
    if s.SMTP_SSL:
        server = smtplib.SMTP_SSL(s.SMTP_HOST, s.SMTP_PORT, context=context, timeout=20)
    else:
        server = smtplib.SMTP(s.SMTP_HOST, s.SMTP_PORT, timeout=20)
        server.starttls(context=context)
    with server:
        if s.SMTP_USER:
            server.login(s.SMTP_USER, s.SMTP_PASSWORD)
        server.send_message(msg)


async def send(to: str, subject: str, text: str, html: str | None = None) -> None:
    s = get_settings()
    msg = EmailMessage()
    msg["From"] = formataddr(("Сплав", s.SMTP_FROM))
    msg["To"] = to
    msg["Subject"] = subject
    msg.set_content(text)
    if html:
        msg.add_alternative(html, subtype="html")
    try:
        await asyncio.to_thread(_send_sync, msg)
    except (smtplib.SMTPException, OSError) as e:
        log.error("SMTP send to %s failed: %s", to, e)
        raise MailError(str(e)) from e
