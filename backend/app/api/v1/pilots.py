from datetime import datetime, timedelta, timezone
from uuid import uuid4

from fastapi import APIRouter, HTTPException

from app.schemas.models import ConfirmPilotResponse, Key, Pilot, PilotCreate

router = APIRouter()
_PILOTS: dict[str, Pilot] = {}
# shared with keys module via import cycle avoidance — simple local grant
_KEYS: dict[str, Key] = {}


@router.get("/pilots", response_model=list[Pilot])
def list_pilots(role: str | None = None):
    return list(_PILOTS.values())


@router.post("/pilots", response_model=Pilot, status_code=201)
def create_pilot(body: PilotCreate):
    pid = str(uuid4())
    pilot = Pilot(
        id=pid,
        taskId=body.taskId,
        developerId=body.developerId,
        kpi=body.kpi or "",
        status="active",
        mentorId=body.mentorId,
    )
    _PILOTS[pid] = pilot
    return pilot


@router.get("/pilots/{id}", response_model=Pilot)
def get_pilot(id: str):
    pilot = _PILOTS.get(id)
    if not pilot:
        raise HTTPException(404, detail="not_found")
    return pilot


@router.post("/pilots/{id}/submit", response_model=Pilot)
def submit(id: str):
    pilot = get_pilot(id)
    updated = pilot.model_copy(update={"status": "awaiting_confirm"})
    _PILOTS[id] = updated
    return updated


@router.post("/pilots/{id}/confirm", response_model=ConfirmPilotResponse)
def confirm(id: str):
    pilot = get_pilot(id)
    updated = pilot.model_copy(update={"status": "confirmed"})
    _PILOTS[id] = updated
    now = datetime.now(timezone.utc)
    key = Key(
        id=str(uuid4()),
        painId=f"pain-{pilot.taskId[:8]}",
        painLabel="stub-pain",
        industry="stub",
        holderDeveloperId=pilot.developerId,
        grantedAt=now.isoformat(),
        expiresAt=(now + timedelta(days=30)).isoformat(),
        daysLeft=30,
        confirmedEffect=pilot.kpi or "KPI confirmed",
    )
    _KEYS[key.id] = key
    return ConfirmPilotResponse(pilot=updated, key=key)


@router.post("/pilots/{id}/fail", response_model=Pilot)
def fail(id: str):
    pilot = get_pilot(id)
    updated = pilot.model_copy(update={"status": "failed"})
    _PILOTS[id] = updated
    return updated
