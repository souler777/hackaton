from fastapi import APIRouter, HTTPException

from app.api.v1 import pilots as pilots_mod
from app.schemas.models import Key

router = APIRouter()


@router.get("/keys", response_model=list[Key])
def list_keys(mine: bool | None = None):
    return list(pilots_mod._KEYS.values())


@router.get("/keys/me", response_model=list[Key])
def my_keys():
    return [k for k in pilots_mod._KEYS.values() if not k.revoked and k.daysLeft > 0]


@router.get("/keys/by-pain", response_model=Key | None)
def by_pain(painId: str, industry: str):
    for k in pilots_mod._KEYS.values():
        if k.painId == painId and k.industry == industry and not k.revoked and k.daysLeft > 0:
            return k
    return None


@router.post("/keys/{id}/revoke", response_model=Key)
def revoke(id: str):
    key = pilots_mod._KEYS.get(id)
    if not key:
        raise HTTPException(404, detail="not_found")
    updated = key.model_copy(update={"revoked": True, "daysLeft": 0})
    pilots_mod._KEYS[id] = updated
    return updated
