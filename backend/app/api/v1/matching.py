from fastapi import APIRouter

from app.schemas.models import MatchItem, OrderCard

router = APIRouter()


@router.get("/tasks/{id}/matches", response_model=list[MatchItem])
def matches(id: str):
    return [
        MatchItem(
            developerId="dev-1",
            matchPercent=72,
            rationale="Stub match by industry/pain",
            categories=["general-ai"],
        )
    ]


@router.get("/orders", response_model=list[OrderCard])
def orders():
    return []
