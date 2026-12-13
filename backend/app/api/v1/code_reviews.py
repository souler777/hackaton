"""Code review of developer projects. Starting a review — the developer; reading reports — everyone."""

from typing import Annotated

from fastapi import APIRouter, Body, File, Form, Request, UploadFile
from sqlalchemy import select

from app.api import examples as EX
from app import models as m
from app.api.deps import Developer, OptionalUser, Session
from app.core.config import get_settings
from app.core.errors import ApiError, conflict, not_found
from app.schemas import convert
from app.schemas.models import CodeReview, CodeReviewCreate
from app.services.code_review import fetch
from app.services.code_review.worker import FINAL, Job

router = APIRouter()

# Several projects can wait in the queue at once (the worker checks them one by one in the background).
MAX_ACTIVE_PER_DEVELOPER = 5
MAX_ACTIVE_UPLOADS = 2  # each queued ZIP is held in memory until its turn


def _same_project(a: m.CodeReview, source: str, repo_key: str | None, name: str) -> bool:
    if a.source != source:
        return False
    if source == "github":
        return _repo_key(a.repo_url) == repo_key
    return a.name.strip().lower() == name.strip().lower()


def _repo_key(url: str | None) -> str | None:
    if not url:
        return None
    try:
        owner, repo, _ = fetch.parse_github(url)
    except fetch.FetchError:
        return url.strip().lower()
    return f"{owner}/{repo}".lower()


async def _start(request: Request, session, profile: m.DeveloperProfile, consent: bool, proof_id: str | None,
                 source: str, repo_url: str | None, name: str, upload: bytes | None) -> m.CodeReview:
    if not get_settings().CODE_REVIEW_ENABLED:
        raise ApiError(503, "code_review_disabled", "Проверка кода временно отключена.")
    if not consent:
        raise ApiError(400, "consent_required", "Нужно согласие на отправку кода на AI-анализ.")
    if proof_id and not any(p.id == proof_id for p in profile.proofs):
        raise not_found("proof_not_found")
    mine = (
        await session.execute(
            select(m.CodeReview).where(m.CodeReview.developer_id == profile.id, m.CodeReview.purpose == "profile")
        )
    ).scalars().all()
    repo_key = _repo_key(repo_url) if source == "github" else None
    same = [r for r in mine if _same_project(r, source, repo_key, name)]
    if any(r.status != "failed" for r in same):
        done = any(r.status == "done" for r in same)
        raise conflict(
            "review_duplicate",
            "Этот проект уже проверен — отчёт в истории проверок." if done else "Этот проект уже стоит в очереди на проверку.",
        )
    active = [r for r in mine if r.status not in FINAL]
    if len(active) >= MAX_ACTIVE_PER_DEVELOPER:
        raise conflict("review_queue_full", f"В очереди уже {len(active)} проекта. Дождитесь, пока часть проверится.")
    if source == "upload" and sum(1 for r in active if r.source == "upload") >= MAX_ACTIVE_UPLOADS:
        raise conflict("review_queue_full", "Два архива уже ждут проверки. Добавьте следующий, когда один из них проверится.")
    # A retry of a failed project replaces the failed entry, so the history has one row per project.
    for r in same:
        await session.delete(r)
    review = m.CodeReview(developer_id=profile.id, proof_id=proof_id, source=source, repo_url=repo_url, name=name)
    session.add(review)
    await session.flush()
    await session.commit()  # the worker reads it from another session
    position = request.app.state.review_queue.put(Job(review.id, repo_url, upload, name))
    if position > 1:
        review.stage = f"В очереди: {position}-й"
    return review


@router.post("/code-reviews", response_model=CodeReview, status_code=202)
async def start_github_review(body: Annotated[CodeReviewCreate, Body(openapi_examples=EX.CODE_REVIEW)], request: Request, profile: Developer, session: Session):
    try:
        owner, repo, _ = fetch.parse_github(body.githubUrl)
    except fetch.FetchError as e:
        raise ApiError(400, e.code, e.message)
    review = await _start(request, session, profile, body.consent, body.proofId, "github", body.githubUrl.strip(), f"{owner}/{repo}", None)
    return convert.code_review(review)


@router.post("/code-reviews/upload", response_model=CodeReview, status_code=202)
async def start_upload_review(
    request: Request,
    profile: Developer,
    session: Session,
    file: UploadFile = File(..., description="ZIP-архив проекта"),
    consent: bool = Form(..., description="Согласие отправить код на AI-анализ"),
    proofId: str | None = Form(None),
):
    limit = get_settings().CODE_REVIEW_MAX_ARCHIVE_MB * 1024 * 1024
    data = await file.read(limit + 1)
    if len(data) > limit:
        raise ApiError(413, "archive_too_large", f"Архив больше {limit // 1024 // 1024} МБ.")
    if not data.startswith(b"PK"):
        raise ApiError(400, "bad_archive", "Нужен ZIP-архив.")
    name = (file.filename or "project.zip").rsplit(".", 1)[0][:200]
    review = await _start(request, session, profile, consent, proofId, "upload", None, name, data)
    return convert.code_review(review)


@router.get("/developers/me/code-reviews", response_model=list[CodeReview])
async def my_reviews(profile: Developer, session: Session):
    res = await session.execute(
        select(m.CodeReview)
        .where(m.CodeReview.developer_id == profile.id, m.CodeReview.purpose == "profile")
        .order_by(m.CodeReview.created_at.desc())
    )
    return [convert.code_review(r, with_report=False) for r in res.scalars()]


@router.get("/developers/{id}/code-reviews", response_model=list[CodeReview])
async def developer_reviews(id: str, session: Session):
    """Public: finished reviews of a developer (without the full report — open one by id)."""
    if await session.get(m.DeveloperProfile, id) is None:
        raise not_found("developer_not_found")
    res = await session.execute(
        select(m.CodeReview)
        .where(m.CodeReview.developer_id == id, m.CodeReview.status == "done", m.CodeReview.purpose == "profile")
        .order_by(m.CodeReview.finished_at.desc())
    )
    return [convert.code_review(r, with_report=False) for r in res.scalars()]


@router.get("/code-reviews/{id}", response_model=CodeReview)
async def get_review(id: str, session: Session, user: OptionalUser):
    """Profile reviews are public. A review of a work result is shown only to the two participants."""
    review = await session.get(m.CodeReview, id)
    if review is None:
        raise not_found("code_review_not_found")
    if review.purpose == "deliverable":
        from app.services import deliverables

        if user is None or not await deliverables.is_participant(session, review.pilot_id, user):
            raise not_found("code_review_not_found")
    return convert.code_review(review)


async def start_deliverable_review(request: Request, session, pilot: m.Pilot, repo_url: str | None, name: str,
                                   upload: bytes | None) -> m.CodeReview:
    """Code review of a work result: no profile limits, not counted as the developer's skill evidence."""
    if not get_settings().CODE_REVIEW_ENABLED:
        raise ApiError(503, "code_review_disabled", "Проверка кода временно отключена.")
    review = m.CodeReview(
        developer_id=pilot.developer_id, source="github" if repo_url else "upload", repo_url=repo_url,
        name=name, purpose="deliverable", pilot_id=pilot.id,
    )
    session.add(review)
    await session.flush()
    await session.commit()
    position = request.app.state.review_queue.put(Job(review.id, repo_url, upload, name))
    if position > 1:
        review.stage = f"В очереди: {position}-й"
    return review
