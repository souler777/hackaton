from fastapi import APIRouter, HTTPException
from uuid import uuid4

from app.schemas.models import AiTaskReview, Task, TaskWrite

router = APIRouter()
_TASKS: dict[str, Task] = {}


@router.get("/tasks", response_model=list[Task])
def list_tasks():
    return list(_TASKS.values())


@router.post("/tasks", response_model=Task, status_code=201)
def create_task(body: TaskWrite):
    tid = str(uuid4())
    task = Task(
        id=tid,
        title=body.title or "",
        industry=body.industry or "",
        pain=body.pain or "",
        constraints=body.constraints or "",
        expectedResult=body.expectedResult or "",
        kpi=body.kpi or "",
        status="draft",
        entrepreneurId="u-stub",
        painId=None,
    )
    _TASKS[tid] = task
    return task


@router.get("/tasks/{id}", response_model=Task)
def get_task(id: str):
    task = _TASKS.get(id)
    if not task:
        raise HTTPException(404, detail="not_found")
    return task


@router.patch("/tasks/{id}", response_model=Task)
def patch_task(id: str, body: TaskWrite):
    task = get_task(id)
    data = body.model_dump(exclude_unset=True)
    updated = task.model_copy(update=data)
    _TASKS[id] = updated
    return updated


@router.post("/tasks/{id}/ai-review", response_model=AiTaskReview)
def ai_review(id: str):
    get_task(id)
    return AiTaskReview(
        aiFlags=["уточните KPI"],
        unrealistic=False,
        hints=["Сделайте KPI измеримым числом"],
    )


@router.post("/tasks/{id}/publish", response_model=Task)
def publish(id: str):
    task = get_task(id)
    if task.unrealistic:
        raise HTTPException(400, detail="unrealistic")
    updated = task.model_copy(update={"status": "published", "painId": task.painId or f"pain-{id[:8]}"})
    _TASKS[id] = updated
    return updated


@router.post("/tasks/upload", response_model=Task, status_code=201)
async def upload():
    return create_task(TaskWrite(title="Uploaded TZ", pain="from file"))
