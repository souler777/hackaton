from typing import Annotated

import io
import re
import zipfile

from fastapi import APIRouter, Body, File, Query, UploadFile
from sqlalchemy import select

from app.api import examples as EX
from app import models as m
from app.api.deps import Entrepreneur, Session, Sweeps, owned_task
from app.core.config import get_settings
from app.core.errors import ApiError
from app.schemas import convert
from app.schemas.models import AiTaskReview, FreezeRequest, Task, TaskWrite
from app.services import tasks as rules
from app.services.ai import get_ai

router = APIRouter()


@router.get("/tasks", response_model=list[Task], dependencies=[Sweeps])
async def list_tasks(user: Entrepreneur, session: Session):
    res = await session.execute(
        select(m.Task).where(m.Task.entrepreneur_id == user.id).order_by(m.Task.created_at.desc())
    )
    return [convert.task(t) for t in res.scalars()]


@router.post("/tasks", response_model=Task, status_code=201)
async def create_task(body: Annotated[TaskWrite, Body(openapi_examples=EX.TASK_CREATE)], user: Entrepreneur, session: Session):
    task = m.Task(entrepreneur_id=user.id, status="draft", ai_flags=[])
    rules.apply_write(task, body.model_dump())
    session.add(task)
    await session.flush()
    return convert.task(task)


def _extract_text(name: str, data: bytes) -> str:
    lower = name.lower()
    if lower.endswith(".docx"):
        try:
            with zipfile.ZipFile(io.BytesIO(data)) as z:
                xml = z.read("word/document.xml").decode("utf-8", "replace")
        except (zipfile.BadZipFile, KeyError):
            return ""
        xml = re.sub(r"</w:p>", "\n", xml)
        return re.sub(r"<[^>]+>", "", xml)
    if lower.endswith((".txt", ".md", ".csv")):
        for enc in ("utf-8", "cp1251"):
            try:
                return data.decode(enc)
            except UnicodeDecodeError:
                continue
    # PDF/DOC: no parser on the prototype — the roadmap step fills the fields.
    return ""


@router.post("/tasks/upload", response_model=Task, status_code=201)
async def upload_task(user: Entrepreneur, session: Session, file: UploadFile = File(...)):
    limit = get_settings().UPLOAD_MAX_BYTES
    data = await file.read(limit + 1)
    if len(data) > limit:
        raise ApiError(413, "file_too_large", f"Файл больше {limit // 1024 // 1024} МБ.")
    name = file.filename or "tz"
    raw = _extract_text(name, data)
    if raw.strip():
        fields = await get_ai().extract_task(raw, name)
    else:
        fields = {"title": f"ТЗ из файла: {name}", "pain": "Загружено из файла — уточните на шагах roadmap."}
    task = m.Task(entrepreneur_id=user.id, status="draft", ai_flags=[])
    rules.apply_write(task, fields)
    session.add(task)
    await session.flush()
    await rules.run_review(task)
    return convert.task(task)


@router.get("/tasks/{id}", response_model=Task, dependencies=[Sweeps])
async def get_task(id: str, user: Entrepreneur, session: Session):
    return convert.task(await owned_task(session, id, user))


@router.patch("/tasks/{id}", response_model=Task)
async def patch_task(id: str, body: Annotated[TaskWrite, Body(openapi_examples=EX.TASK_PATCH)], user: Entrepreneur, session: Session):
    task = await owned_task(session, id, user)
    data = body.model_dump(exclude_unset=True)
    rules.apply_write(task, data)
    await rules.record_edit(session, task)
    await session.flush()
    return convert.task(task)


@router.post("/tasks/{id}/ai-review", response_model=AiTaskReview)
async def ai_review(id: str, user: Entrepreneur, session: Session):
    task = await owned_task(session, id, user)
    return AiTaskReview(**await rules.run_review(task))


@router.post("/tasks/{id}/publish", response_model=Task, responses={400: {"description": "task_unrealistic"}})
async def publish(
    id: str,
    user: Entrepreneur,
    session: Session,
    force: bool = Query(False, description="Опубликовать вопреки вердикту AI; на карточке будет пометка publishedForced"),
):
    task = await owned_task(session, id, user)
    await rules.publish(session, task, force)
    await session.flush()
    return convert.task(task)


@router.post("/tasks/{id}/freeze", response_model=Task)
async def freeze(id: str, user: Entrepreneur, session: Session, body: Annotated[FreezeRequest | None, Body(openapi_examples=EX.FREEZE)] = None):
    task = await owned_task(session, id, user)
    await rules.freeze(session, task, body.reason if body else None)
    await session.flush()
    return convert.task(task)


@router.post("/tasks/{id}/unfreeze", response_model=Task)
async def unfreeze(id: str, user: Entrepreneur, session: Session):
    task = await owned_task(session, id, user)
    rules.unfreeze(task)
    await session.flush()
    return convert.task(task)
