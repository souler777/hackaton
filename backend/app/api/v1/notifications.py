from fastapi import APIRouter

from app.schemas.models import Notification

router = APIRouter()
_NOTES: list[Notification] = []


@router.get("/notifications", response_model=list[Notification])
def list_notifications():
    return _NOTES


@router.post("/notifications/{id}/read", status_code=204)
def read(id: str):
    for n in _NOTES:
        if n.id == id:
            n.read = True
            break
