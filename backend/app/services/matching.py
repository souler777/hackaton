"""Evidence-based matching (docs/product.md → «Подбор»): confirmed pilots on similar pains weigh most,
then confirmed pilots in the industry, AI-verified categories, and proofs. Stars and self-promotion do not count."""

from dataclasses import dataclass, field

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app import models as m
from app.services import text as tx
from app.services.ai_dictionaries import CATEGORY_KEYWORDS


VERDICT_RU = {"expert": "эксперт", "partial": "уверенно", "weak": "начальный"}


@dataclass
class DevContext:
    profile: m.DeveloperProfile
    confirmed: list[m.Task] = field(default_factory=list)


async def load_developers(session: AsyncSession, only_ids: set[str] | None = None) -> list[DevContext]:
    q = select(m.DeveloperProfile).options(
        selectinload(m.DeveloperProfile.categories), selectinload(m.DeveloperProfile.proofs)
    )
    if only_ids is not None:
        q = q.where(m.DeveloperProfile.id.in_(only_ids))
    profiles = (await session.execute(q)).scalars().all()
    pilots = await session.execute(
        select(m.Pilot, m.Task).join(m.Task, m.Task.id == m.Pilot.task_id).where(m.Pilot.status == "confirmed")
    )
    by_dev: dict[str, list[m.Task]] = {}
    for pilot, task in pilots.all():
        by_dev.setdefault(pilot.developer_id, []).append(task)
    return [DevContext(p, by_dev.get(p.id, [])) for p in profiles]


def score(dev: DevContext, task: m.Task) -> tuple[float, str, list[str]]:
    task_text = f"{task.title} {task.pain}"
    task_stems = tx.stems(f"{task.title} {task.pain} {task.constraints} {task.kpi}")
    industry = tx.normalize_industry(task.industry)
    reasons: list[str] = []
    total = 0.0

    # 1. Confirmed pilots on the same / similar pain — the main currency of trust.
    best_sim, best_task = 0.0, None
    for done in dev.confirmed:
        if done.id == task.id:
            continue
        sim = 1.0 if task.pain_id and done.pain_id == task.pain_id else tx.closeness(task_text, f"{done.title} {done.pain}")
        if sim > best_sim:
            best_sim, best_task = sim, done
    if best_task and best_sim >= 0.25:
        total += 40 * min(1.0, best_sim * 1.25)
        reasons.append(f"подтверждённый результат по похожей задаче: «{best_task.title}»")

    # 2. Confirmed pilots in the same industry.
    same_industry = sum(1 for d in dev.confirmed if tx.normalize_industry(d.industry) == industry and industry != "general")
    if same_industry:
        total += 7.5 * min(2, same_industry)
        reasons.append(f"подтверждённых работ в отрасли «{task.industry}»: {same_industry}")

    # 3. AI-verified categories relevant to the task.
    best_cat, best_cat_score = None, 0.0
    for cat in dev.profile.categories:
        keywords = CATEGORY_KEYWORDS.get(cat.name, [])
        relevant = any(tx.matches_keyword(task_stems, kw) for kw in keywords) or bool(tx.stems(cat.name) & task_stems)
        if relevant and cat.score > best_cat_score:
            best_cat, best_cat_score = cat, cat.score
    if best_cat:
        total += 25 * best_cat_score / 100
        reasons.append(f"навык «{best_cat.name}» — {round(best_cat_score)}/100 ({VERDICT_RU.get(best_cat.verdict, best_cat.verdict)})")

    # 4. Proofs close to the task.
    best_proof, best_proof_sim = None, 0.0
    for p in dev.profile.proofs:
        sim = tx.closeness(task_text, f"{p.title} {p.note or ''}")
        if sim > best_proof_sim:
            best_proof, best_proof_sim = p, sim
    if best_proof and best_proof_sim > 0:
        total += 20 * min(1.0, best_proof_sim * 1.5)
        reasons.append(f"кейс «{best_proof.title}»")

    # 5. No direct evidence yet, but a verified profile: a small base from the overall index, so new developers
    #    with checked projects appear in the list (below anyone with real evidence on this task).
    if total == 0 and dev.profile.categories:
        index = sum(c.score for c in dev.profile.categories) / len(dev.profile.categories)
        total = 3 + 9 * index / 100
        top = max(dev.profile.categories, key=lambda c: c.score)
        reasons.append(f"прямых совпадений нет; проверенный профиль, сильнее всего — «{top.name}» ({round(top.score)}/100)")

    percent = round(min(99.0, total))
    rationale = _sentence("; ".join(reasons)) if reasons else "Нет подтверждённых фактов по этой задаче."
    categories = [c.name for c in dev.profile.categories]
    return percent, rationale, categories


def budget_label(task: m.Task) -> str:
    if task.budget:
        return f"{task.budget:,} ₽".replace(",", " ")
    return tx.parse_budget(task.expected_result)


def _sentence(text: str) -> str:
    return text[:1].upper() + text[1:]
