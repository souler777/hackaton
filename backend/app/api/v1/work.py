"""Files, work results (deliverables), a developer's works for the profile, and the live-update snapshot."""

from __future__ import annotations

import hashlib

from fastapi import APIRouter, File, Form, Request, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy import func, or_, select

from app import models as m
from app.api.deps import CurrentUser, Developer, Session
from app.core.errors import ApiError, not_found
from app.schemas import convert
from app.schemas.models import Deliverable, DeveloperWork, Updates
from app.services import chats as chat_svc
from app.services import deliverables as svc
from app.services import files as file_store
from app.services.code_review import fetch

router = APIRouter()


# ---------- files ----------


@router.get("/files/{id}", response_class=FileResponse, responses={200: {"content": {"application/octet-stream": {}}}})
async def download(id: str, user: CurrentUser, session: Session):
    """Download a chat attachment or a work result. Only the participants of that chat or work."""
    f = await file_store.get_readable(session, id, user)
    path = file_store.disk_path(f)
    if not path.exists():
        raise not_found("file_not_found")
    # Always as an attachment and with nosniff: a sent HTML or SVG must never run on our origin.
    return FileResponse(
        path,
        media_type=f.mime if f.mime.startswith(("image/", "application/pdf")) else "application/octet-stream",
        filename=f.name,
        headers={"X-Content-Type-Options": "nosniff", "Cache-Control": "private, max-age=0"},
        content_disposition_type="attachment",
    )


# ---------- work results ----------


async def _out(session, items: list[m.Deliverable]) -> list[Deliverable]:
    ids = {d.file_id for d in items if d.file_id}
    by_id = {}
    if ids:
        by_id = {f.id: f for f in (await session.execute(select(m.StoredFile).where(m.StoredFile.id.in_(ids)))).scalars()}
    return [convert.deliverable(d, by_id.get(d.file_id)) for d in items]


@router.get("/pilots/{id}/deliverables", response_model=list[Deliverable])
async def list_deliverables(id: str, user: CurrentUser, session: Session):
    pilot, _, _ = await svc.load(session, id, user)
    items = await svc.list_for(session, pilot.id)
    await sync_review_status(session, items)
    return await _out(session, items)


@router.post("/pilots/{id}/deliverables", response_model=Deliverable, status_code=201)
async def add_deliverable(
    id: str,
    user: CurrentUser,
    session: Session,
    file: UploadFile | None = File(None, description="Файл результата (ZIP с кодом, документ, таблица…)"),
    repoUrl: str | None = Form(None, max_length=500, description="Ссылка на репозиторий вместо файла"),
    note: str = Form("", max_length=4000, description="Что сделано, как проверить"),
):
    """The developer hands in a result: a file or a repository link. It also appears in the chat."""
    pilot, task, role = await svc.load(session, id, user)
    svc.ensure_developer(role)
    svc.ensure_open(pilot)
    if (file is None) == (not repoUrl):
        raise ApiError(422, "validation_error", {"message": "Нужен либо файл, либо ссылка на репозиторий."})
    stored = None
    if file is not None:
        stored = await file_store.save(session, file, user, pilot_id=pilot.id)
        d = m.Deliverable(pilot_id=pilot.id, kind="file", file_id=stored.id, note=note.strip())
    else:
        url = repoUrl.strip()
        if not url.lower().startswith(("https://", "http://")):
            raise ApiError(400, "bad_repo_url", "Ссылка должна начинаться с https://")
        d = m.Deliverable(pilot_id=pilot.id, kind="repo", url=url, note=note.strip())
    session.add(d)
    await session.flush()

    what = f"файл «{stored.name}»" if stored else f"репозиторий {d.url}"
    text = f"Сдаю результат: {what}." + (f"\n{d.note}" if d.note else "")
    chat = (
        await session.execute(select(m.Chat).where(m.Chat.task_id == task.id, m.Chat.developer_id == pilot.developer_id))
    ).scalars().first()
    if chat is None:
        await chat_svc.system_note(session, task, pilot.developer_id, "Исполнитель начал сдавать результат.", pilot)
        chat = (
            await session.execute(select(m.Chat).where(m.Chat.task_id == task.id, m.Chat.developer_id == pilot.developer_id))
        ).scalars().first()
    await chat_svc.send(session, chat, "developer", user, text, stored)
    return (await _out(session, [d]))[0]


@router.post("/deliverables/{id}/review", response_model=Deliverable)
async def review_deliverable(id: str, user: CurrentUser, session: Session, request: Request):
    """Ask the AI to look at a result. Code (GitHub, ZIP) → code review (GET /code-reviews/{reviewId});
    a document → read and compared with the goal of the work, answer in aiSummary."""
    d = await session.get(m.Deliverable, id)
    if d is None:
        raise not_found("deliverable_not_found")
    pilot, task, _ = await svc.load(session, d.pilot_id, user)
    if d.ai_status in ("running", "done") and (d.review_id or d.ai_summary):
        return (await _out(session, [d]))[0]

    from app.api.v1.code_reviews import start_deliverable_review

    f = await session.get(m.StoredFile, d.file_id) if d.file_id else None
    if d.kind == "repo":
        try:
            owner, repo, _ = fetch.parse_github(d.url or "")
        except fetch.FetchError:
            d.ai_status = "failed"
            d.ai_summary = {"error": "AI умеет открывать только публичные репозитории GitHub. Пришлите код архивом."}
            return (await _out(session, [d]))[0]
        review = await start_deliverable_review(request, session, pilot, d.url, f"{owner}/{repo}", None)
        d.review_id, d.ai_status = review.id, "running"
    elif f is not None and f.name.lower().endswith(".zip"):
        data = file_store.read_bytes(f)
        if not data.startswith(b"PK"):
            raise ApiError(400, "bad_archive", "Файл не похож на ZIP-архив.")
        review = await start_deliverable_review(request, session, pilot, None, f.name.rsplit(".", 1)[0][:200], data)
        d.review_id, d.ai_status = review.id, "running"
    elif f is not None:
        await svc.review_document(d, f, pilot, task)
    else:
        raise not_found("file_not_found")
    await session.flush()
    return (await _out(session, [d]))[0]


async def sync_review_status(session, items: list[m.Deliverable]) -> None:
    """A deliverable code review finishes in the worker: mirror its status here."""
    for d in items:
        if d.review_id and d.ai_status == "running":
            r = await session.get(m.CodeReview, d.review_id)
            if r and r.status in ("done", "failed"):
                d.ai_status = r.status


# ---------- developer works on the profile ----------


async def _works(session, developer_id: str, only_confirmed: bool) -> list[DeveloperWork]:
    q = (
        select(m.Pilot, m.Task)
        .join(m.Task, m.Task.id == m.Pilot.task_id)
        .where(m.Pilot.developer_id == developer_id)
        .order_by(m.Pilot.created_at.desc())
    )
    if only_confirmed:
        q = q.where(m.Pilot.status == "confirmed")
    out = []
    for pilot, task in (await session.execute(q)).all():
        key = (await session.execute(select(m.Key).where(m.Key.pilot_id == pilot.id))).scalars().first()
        n = (await session.execute(select(func.count(m.Deliverable.id)).where(m.Deliverable.pilot_id == pilot.id))).scalar_one()
        out.append(
            DeveloperWork(
                pilotId=pilot.id, taskTitle=task.title, industry=task.industry, result=pilot.kpi, status=pilot.status,
                confirmedEffect=key.confirmed_effect if key else None, startedAt=pilot.created_at,
                closedAt=pilot.closed_at, deliverables=n,
            )
        )
    return out


@router.get("/developers/me/works", response_model=list[DeveloperWork])
async def my_works(profile: Developer, session: Session):
    """All my works: in progress, waiting for the check, accepted, not accepted."""
    return await _works(session, profile.id, only_confirmed=False)


@router.get("/developers/{id}/works", response_model=list[DeveloperWork])
async def public_works(id: str, session: Session):
    """Public: works the customer accepted — the strongest evidence on the profile."""
    if await session.get(m.DeveloperProfile, id) is None:
        raise not_found("developer_not_found")
    return await _works(session, id, only_confirmed=True)


# ---------- live updates ----------


@router.get("/me/updates", response_model=Updates)
async def updates(user: CurrentUser, session: Session):
    """Cheap snapshot for polling every few seconds. A changed `signature` means: refresh lists."""
    parts: list[str] = []
    unread_n = (
        await session.execute(select(func.count(m.Notification.id)).where(m.Notification.user_id == user.id, m.Notification.read.is_(False)))
    ).scalar_one()
    last = (
        await session.execute(
            select(m.Notification).where(m.Notification.user_id == user.id, m.Notification.read.is_(False))
            .order_by(m.Notification.created_at.desc()).limit(1)
        )
    ).scalars().first()
    parts.append(f"n:{unread_n}:{last.id if last else ''}")

    dev_id = await svc.developer_profile_id(session, user)
    cond = m.Chat.entrepreneur_id == user.id
    if dev_id:
        cond = or_(cond, m.Chat.developer_id == dev_id)
    chats_unread = 0
    for chat in (await session.execute(select(m.Chat).where(cond))).scalars():
        role = "entrepreneur" if chat.entrepreneur_id == user.id else "developer"
        n = await chat_svc.unread_count(session, chat, role)
        chats_unread += n
        parts.append(f"c:{chat.id}:{chat.last_message_at}:{n}")

    if dev_id:
        pq = select(m.Pilot).where(m.Pilot.developer_id == dev_id)
    else:
        pq = select(m.Pilot).join(m.Task, m.Task.id == m.Pilot.task_id).where(m.Task.entrepreneur_id == user.id)
    pilots = list((await session.execute(pq)).scalars())
    for p in pilots:
        parts.append(f"p:{p.id}:{p.status}")
    if pilots:
        items = list(
            (await session.execute(select(m.Deliverable).where(m.Deliverable.pilot_id.in_([p.id for p in pilots])))).scalars()
        )
        await sync_review_status(session, items)
        parts.extend(f"d:{d.id}:{d.ai_status}" for d in items)

    signature = hashlib.sha1("|".join(sorted(parts)).encode()).hexdigest()[:16]
    return Updates(signature=signature, notificationsUnread=unread_n, chatsUnread=chats_unread, lastNotification=last.text if last else None)

