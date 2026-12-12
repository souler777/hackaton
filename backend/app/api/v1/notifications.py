from fastapi import APIRouter, Response
from sqlalchemy import select

from app import models as m
from app.api.deps import CurrentUser, Session, Sweeps
from app.core.errors import not_found
from app.schemas import convert
from app.schemas.models import Notification

router = APIRouter()


@router.get("/notifications", response_model=list[Notification], dependencies=[Sweeps])
async def list_notifications(user: CurrentUser, session: Session):
    res = await session.execute(
        select(m.Notification).where(m.Notification.user_id == user.id).order_by(m.Notification.created_at.desc())
    )
    return [convert.notification(n) for n in res.scalars()]


@router.post("/notifications/{id}/read", status_code=204, response_class=Response)
async def mark_read(id: str, user: CurrentUser, session: Session):
    n = await session.get(m.Notification, id)
    if n is None or n.user_id != user.id:
        raise not_found("notification_not_found")
    n.read = True
    await session.flush()
    return Response(status_code=204)
