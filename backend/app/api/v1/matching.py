from fastapi import APIRouter
from sqlalchemy import select

from app import models as m
from app.api.deps import Developer, Entrepreneur, Session, Sweeps, owned_task
from app.schemas.models import MatchItem, OrderCard
from app.services import keys as key_rules
from app.services import matching
from app.services import text as tx

router = APIRouter()

MAX_MATCHES = 20


@router.get("/tasks/{id}/matches", response_model=list[MatchItem], dependencies=[Sweeps])
async def task_matches(id: str, user: Entrepreneur, session: Session):
    task = await owned_task(session, id, user)
    if task.status == "published":
        task.status = "matching"

    # A held key means similar orders go only to the holder (docs/domain.md → Key).
    key = await key_rules.active_key_for_pain(session, task.pain_id, task.industry)
    devs = await matching.load_developers(session, {key.holder_developer_id} if key else None)

    items: list[MatchItem] = []
    for dev in devs:
        percent, rationale, categories = matching.score(dev, task)
        if key:
            rationale = f"Держит ключ на эту задачу. {rationale}"
        elif percent <= 0:
            continue
        items.append(MatchItem(developerId=dev.profile.id, matchPercent=percent, rationale=rationale, categories=categories))
    items.sort(key=lambda i: (-i.matchPercent, i.developerId))
    return items[:MAX_MATCHES]


@router.get("/orders", response_model=list[OrderCard], dependencies=[Sweeps])
async def orders(profile: Developer, session: Session):
    res = await session.execute(
        select(m.Task).where(m.Task.status.in_(("published", "matching"))).order_by(m.Task.published_at.desc())
    )
    tasks = res.scalars().all()
    keys = await key_rules.active_keys_index(session)
    [me] = await matching.load_developers(session, {profile.id})

    cards: list[OrderCard] = []
    for task in tasks:
        key = keys.get((task.pain_id, tx.normalize_industry(task.industry)))
        percent, _, _ = matching.score(me, task)
        cards.append(
            OrderCard(
                id=task.id,
                taskId=task.id,
                title=task.title,
                pain=task.pain,
                industry=task.industry,
                budget=matching.budget_label(task),
                deadline=tx.parse_deadline(task.expected_result),
                matchPercent=percent,
                access=key_rules.access_for(key, profile.id),
                keyHolderId=key.holder_developer_id if key else None,
                constraints=task.constraints,
                kpi=task.kpi,
                expectedResult=task.expected_result,
                budgetRub=task.budget,
                publishedForced=bool(task.published_forced),
            )
        )
    order = {"exclusive-you": 0, "open": 1, "locked-by-other": 2}
    cards.sort(key=lambda c: (order[c.access], -c.matchPercent))
    return cards
