"""Expertise recompute: AI maps evidence to categories; the score is computed from facts on the server."""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app import models as m
from app.services.ai import Evidence, MockAi, get_ai

PROOF_POINTS = 25
PILOT_POINTS = 35


def points_for_review(overall: int) -> int:
    """A reviewed project weighs 10..40 depending on its code review score."""
    return 10 + round(overall * 0.3)


def verdict_for(score: float) -> str:
    # Same thresholds as the frontend store (stores/developer.ts → verdictFor).
    if score >= 85:
        return "expert"
    if score >= 60:
        return "partial"
    return "weak"


async def recompute(
    session: AsyncSession, profile: m.DeveloperProfile, ai: MockAi | None = None
) -> list[m.ExpertiseCategory]:
    evidence = [Evidence(p.id, f"{p.kind} {p.title} {p.note or ''}") for p in profile.proofs]
    pilots = await session.execute(
        select(m.Pilot, m.Task)
        .join(m.Task, m.Task.id == m.Pilot.task_id)
        .where(m.Pilot.developer_id == profile.id, m.Pilot.status == "confirmed")
    )
    for pilot, task in pilots.all():
        evidence.append(Evidence(pilot.id, f"{task.title} {task.pain} {task.industry} {pilot.kpi}", confirmed_pilot=True))

    confirmed_ids = {e.id for e in evidence if e.confirmed_pilot}
    mapped = await (ai or get_ai()).map_expertise(evidence)

    # Finished code reviews: their AI-confirmed categories get the review as evidence.
    reviews = await session.execute(
        select(m.CodeReview).where(
            m.CodeReview.developer_id == profile.id, m.CodeReview.status == "done", m.CodeReview.purpose == "profile"
        )
    )
    review_points: dict[str, int] = {}
    by_name = {item["name"]: item for item in mapped}
    for r in reviews.scalars():
        review_points[r.id] = points_for_review(r.overall_score or 0)
        for name in ((r.report or {}).get("platform") or {}).get("expertise", []):
            item = by_name.setdefault(name, {"name": name, "evidenceIds": [], "rationale": "Подтверждено ревью кода."})
            if item not in mapped:
                mapped.append(item)
            item["evidenceIds"].append(r.id)

    # One category per name: the AI map and the code reviews may both name the same category.
    merged: dict[str, dict] = {}
    for item in mapped:
        into = merged.setdefault(item["name"], {**item, "evidenceIds": []})
        into["evidenceIds"].extend(item["evidenceIds"])
    mapped = list(merged.values())

    profile.categories.clear()
    await session.flush()
    for item in mapped:
        ids = list(dict.fromkeys(item["evidenceIds"]))
        n_pilots = sum(1 for i in ids if i in confirmed_ids)
        n_reviews = sum(1 for i in ids if i in review_points)
        n_proofs = len(ids) - n_pilots - n_reviews
        score = float(min(100, PROOF_POINTS * n_proofs + PILOT_POINTS * n_pilots + sum(review_points[i] for i in ids if i in review_points)))
        facts = f"Доказательств: {n_proofs}, подтверждённых работ: {n_pilots}, проверенных проектов: {n_reviews}."
        profile.categories.append(
            m.ExpertiseCategory(
                name=item["name"],
                score=score,
                verdict=verdict_for(score),
                evidence_ids=ids,
                ai_rationale=f"{item.get('rationale') or ''} {facts}".strip(),
            )
        )
    await session.flush()
    profile.categories.sort(key=lambda c: -c.score)
    return list(profile.categories)
