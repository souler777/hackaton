"""Code review of developer projects. Starting a review — the developer; reading reports — everyone."""

from typing import Annotated

from fastapi import APIRouter, Body, File, Form, Request, UploadFile
from sqlalchemy import select

from app.api import examples as EX
from app import models as m
from app.api.deps import Developer, Session
from app.core.config import get_settings
from app.core.errors import ApiError, conflict, not_found
from app.schemas import convert
from app.schemas.models import CodeReview, CodeReviewCreate
from app.services.code_review import fetch
from app.services.code_review.worker import FINAL, Job

router = APIRouter()


async def _start(request: Request, session, profile: m.DeveloperProfile, consent: bool, proof_id: str | None,
                 source: str, repo_url: str | None, name: str, upload: bytes | None) -> m.CodeReview:
    if not get_settings().CODE_REVIEW_ENABLED:
        raise ApiError(503, "code_review_disabled", "Проверка кода временно отключена.")
    if not consent:
        raise ApiError(400, "consent_required", "Нужно согласие на отправку кода на AI-анализ.")
    if proof_id and not any(p.id == proof_id for p in profile.proofs):
        raise not_found("proof_not_found")
    active = await session.execute(
        select(m.CodeReview.id).where(m.CodeReview.developer_id == profile.id, m.CodeReview.status.not_in(FINAL))
    )
    if active.scalars().first():
        raise conflict("review_in_progress", "Дождитесь окончания текущей проверки.")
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
        select(m.CodeReview).where(m.CodeReview.developer_id == profile.id).order_by(m.CodeReview.created_at.desc())
    )
    return [convert.code_review(r, with_report=False) for r in res.scalars()]


@router.get("/developers/{id}/code-reviews", response_model=list[CodeReview])
async def developer_reviews(id: str, session: Session):
    """Public: finished reviews of a developer (without the full report — open one by id)."""
    if await session.get(m.DeveloperProfile, id) is None:
        raise not_found("developer_not_found")
    res = await session.execute(
        select(m.CodeReview)
        .where(m.CodeReview.developer_id == id, m.CodeReview.status == "done")
        .order_by(m.CodeReview.finished_at.desc())
    )
    return [convert.code_review(r, with_report=False) for r in res.scalars()]


@router.get("/code-reviews/{id}", response_model=CodeReview)
async def get_review(id: str, session: Session):
    """Public: status while running, the full report when done."""
    review = await session.get(m.CodeReview, id)
    if review is None:
        raise not_found("code_review_not_found")
    return convert.code_review(review)
