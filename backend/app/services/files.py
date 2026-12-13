"""File storage for chat attachments and work results.

Bytes go to FILES_DIR/<yyyymm>/<file id> — the stored name never comes from the user. Every download is
checked against the participants of the chat or the work the file belongs to.
"""

from __future__ import annotations

import hashlib
import mimetypes
import re
from pathlib import Path

from fastapi import UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from app import models as m
from app.core import clock
from app.core.config import get_settings
from app.core.errors import ApiError, forbidden, not_found
from app.db.base import new_id

CHUNK = 1024 * 1024


def root() -> Path:
    return Path(get_settings().FILES_DIR).resolve()


def clean_name(name: str | None) -> str:
    base = (name or "file").replace("\\", "/").rsplit("/", 1)[-1]
    base = re.sub(r"[\x00-\x1f<>:\"|?*]", "_", base).strip(" .") or "file"
    return base[:200]


async def save(session: AsyncSession, upload: UploadFile, owner: m.User, *, chat_id: str | None = None,
               pilot_id: str | None = None) -> m.StoredFile:
    limit = get_settings().FILE_MAX_MB * 1024 * 1024
    file_id = new_id("file")
    rel = f"{clock.now():%Y%m}/{file_id}"
    target = root() / rel
    target.parent.mkdir(parents=True, exist_ok=True)
    digest, size = hashlib.sha256(), 0
    try:
        with target.open("wb") as out:
            while chunk := await upload.read(CHUNK):
                size += len(chunk)
                if size > limit:
                    raise ApiError(413, "file_too_large", f"Файл больше {limit // 1024 // 1024} МБ.")
                digest.update(chunk)
                out.write(chunk)
    except BaseException:
        target.unlink(missing_ok=True)
        raise
    if size == 0:
        target.unlink(missing_ok=True)
        raise ApiError(400, "empty_file", "Файл пустой.")
    name = clean_name(upload.filename)
    mime = upload.content_type or mimetypes.guess_type(name)[0] or "application/octet-stream"
    stored = m.StoredFile(
        id=file_id, owner_user_id=owner.id, chat_id=chat_id, pilot_id=pilot_id, name=name, size=size,
        mime=mime[:120], sha256=digest.hexdigest(), path=rel,
    )
    session.add(stored)
    await session.flush()
    return stored


def disk_path(f: m.StoredFile) -> Path:
    p = (root() / f.path).resolve()
    if root() not in p.parents:  # never follow a path outside the storage
        raise not_found("file_not_found")
    return p


def read_bytes(f: m.StoredFile) -> bytes:
    return disk_path(f).read_bytes()


async def can_read(session: AsyncSession, f: m.StoredFile, user: m.User) -> bool:
    if f.owner_user_id == user.id:
        return True
    dev_id = None
    if user.role == "developer":
        from sqlalchemy import select

        dev_id = (
            await session.execute(select(m.DeveloperProfile.id).where(m.DeveloperProfile.user_id == user.id))
        ).scalars().first()
    if f.chat_id:
        chat = await session.get(m.Chat, f.chat_id)
        if chat and (chat.entrepreneur_id == user.id or (dev_id and chat.developer_id == dev_id)):
            return True
    if f.pilot_id:
        pilot = await session.get(m.Pilot, f.pilot_id)
        if pilot:
            task = await session.get(m.Task, pilot.task_id)
            if (task and task.entrepreneur_id == user.id) or (dev_id and pilot.developer_id == dev_id):
                return True
    return False


async def get_readable(session: AsyncSession, file_id: str, user: m.User) -> m.StoredFile:
    f = await session.get(m.StoredFile, file_id)
    if f is None:
        raise not_found("file_not_found")
    if not await can_read(session, f, user):
        raise forbidden("not_file_participant", "Файл доступен только участникам переписки или работы.")
    return f


def out(f: m.StoredFile | None):
    from app.schemas.models import FileInfo

    if f is None:
        return None
    return FileInfo(id=f.id, name=f.name, size=f.size, mime=f.mime, createdAt=f.created_at)
