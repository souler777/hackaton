"""Code review pipeline: fetch → static facts → overview → file review → verification → scores → text."""

from __future__ import annotations

import logging

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app import models as m
from app.core import clock
from app.core.config import get_settings
from app.services import text as tx
from app.services.ai import get_ai
from app.services.code_review import fetch, llm, scoring, static

log = logging.getLogger("app.code_review")

AUTHOR_SHARE_WARN = 0.5


async def _set(maker: async_sessionmaker[AsyncSession], review_id: str, **fields) -> None:
    async with maker() as s:
        review = await s.get(m.CodeReview, review_id)
        if review:
            for k, v in fields.items():
                setattr(review, k, v)
            await s.commit()


def _resolve_file(snap: fetch.Snapshot, path: str) -> str | None:
    path = str(path or "").strip().lstrip("./")
    if path in snap.files:
        return path
    matches = [p for p in snap.files if p.endswith("/" + path)]
    return matches[0] if len(matches) == 1 else None


def normalize(snap: fetch.Snapshot, raw: list, source: str) -> list[dict]:
    """Keep only findings that point at a real file and line; coerce fields; dedupe."""
    out, seen = [], set()
    for f in raw or []:
        if not isinstance(f, dict):
            continue
        path = _resolve_file(snap, f.get("file", ""))
        try:
            line = int(f.get("line") or 0)
        except (TypeError, ValueError):
            continue
        if not path or not (1 <= line <= len(snap.files[path].splitlines())):
            continue
        title = str(f.get("title") or "").strip()[:200]
        if not title:
            continue
        key = (path, line, title.lower())
        if key in seen:
            continue
        seen.add(key)
        try:
            effort = float(f.get("effortHours") or 1)
        except (TypeError, ValueError):
            effort = 1.0
        out.append({
            "file": path,
            "line": line,
            "category": f.get("category") if f.get("category") in llm.CATEGORIES else "codeQuality",
            "severity": f.get("severity") if f.get("severity") in llm.SEVERITIES else "minor",
            "title": title,
            "why": str(f.get("why") or "")[:800],
            "fix": str(f.get("fix") or "")[:800],
            "effortHours": round(max(0.25, min(40.0, effort)), 2),
            "source": source,
            "verified": None,
        })
    return out


def merge_duplicates(findings: list[dict]) -> list[dict]:
    """Two passes often report one problem twice: same file, lines within 3, similar title → keep the stronger one."""
    rank = {"critical": 0, "major": 1, "minor": 2}
    kept: list[dict] = []
    for f in sorted(findings, key=lambda x: (rank[x["severity"]], x["verified"] is not True)):
        dup = next(
            (k for k in kept if k["file"] == f["file"] and abs(k["line"] - f["line"]) <= 3
             and (tx.closeness(k["title"], f["title"]) >= 0.4 or k["category"] == f["category"] == "security" and abs(k["line"] - f["line"]) <= 1)),
            None,
        )
        if dup is None:
            kept.append(f)
    return kept


def chunks(snap: fetch.Snapshot, ordered: list[str]) -> list[list[str]]:
    s = get_settings()
    result, current, size = [], [], 0
    for path in ordered:
        lang = static.language_of(path)
        if not lang or lang in static.MARKUP or static.is_test(path):
            continue
        n = min(len(snap.files[path]), s.CODE_REVIEW_CHUNK_CHARS)
        if current and size + n > s.CODE_REVIEW_CHUNK_CHARS:
            result.append(current)
            current, size = [], 0
            if len(result) >= s.CODE_REVIEW_MAX_CHUNKS:
                break
        current.append(path)
        size += n
    if current and len(result) < s.CODE_REVIEW_MAX_CHUNKS:
        result.append(current)
    return result


async def similar_orders(session: AsyncSession, text: str) -> list[dict]:
    res = await session.execute(select(m.Task).where(m.Task.status.in_(("published", "matching"))))
    scored = []
    for t in res.scalars():
        sim = tx.closeness(text, f"{t.title} {t.pain} {t.industry}")
        if sim >= 0.2:
            scored.append((sim, t))
    return [{"taskId": t.id, "title": t.title, "similarity": round(sim, 2)} for sim, t in sorted(scored, key=lambda x: -x[0])[:3]]


async def run(maker: async_sessionmaker[AsyncSession], review_id: str, github_url: str | None, upload: bytes | None, upload_name: str) -> None:
    s = get_settings()
    try:
        await _set(maker, review_id, status="fetching", stage="Загружаем код", progress=5, started_at=clock.now())
        snap = await fetch.fetch_github(github_url) if github_url else fetch.read_zip(upload or b"", upload_name)
        await _set(maker, review_id, status="analyzing", stage="Считаем метрики", progress=20, name=snap.name, commit_sha=snap.commit)

        facts = static.collect(snap)
        facts["hasLockfile"] = bool(snap.lockfiles)
        facts["vulnerabilities"] = await static.vulnerabilities(facts["dependencies"]) if s.OSV_ENABLED else None

        reviewer = llm.get_reviewer()
        hot = {h["file"] for h in facts["complexity"]["hotspots"]}
        overview_files = static.key_files(snap, hot, s.CODE_REVIEW_OVERVIEW_CHARS)
        await _set(maker, review_id, status="reviewing", stage="Разбираем архитектуру", progress=35)
        overview = await reviewer.overview(snap, facts, overview_files)

        findings = normalize(snap, overview.get("findings", []), "overview")
        ordered = static.key_files(snap, hot, 10**9)
        parts = chunks(snap, ordered)
        for i, part in enumerate(parts, 1):
            await _set(maker, review_id, stage=f"Ревью файлов: часть {i} из {len(parts)}", progress=35 + int(40 * i / max(1, len(parts))))
            findings += normalize(snap, await reviewer.review_chunk(snap, part, facts), "files")
        # Secrets are certain facts: report them as verified critical findings.
        for sec in facts["secrets"]:
            findings.append({
                "file": sec["file"], "line": sec["line"], "category": "security", "severity": "critical",
                "title": f"В коде лежит {sec['kind']}", "why": "Секрет в репозитории доступен любому, кто видит код.",
                "fix": "Удалить из кода и истории, перевыпустить секрет, хранить в переменных окружения.",
                "effortHours": 1, "source": "static", "verified": True,
            })

        findings = merge_duplicates(findings)
        await _set(maker, review_id, stage="Перепроверяем находки второй моделью", progress=80)
        to_check = [f for f in findings if f["source"] != "static" and f["severity"] in ("critical", "major")][:25]
        verdicts = await reviewer.verify(snap, to_check)
        for f, v in zip(to_check, verdicts):
            f["verified"] = v
        # Minor findings are not re-checked (verified stays None) — they weigh little in the score.
        findings = merge_duplicates([f for f in findings if f["verified"] is not False])
        order = {"critical": 0, "major": 1, "minor": 2}
        findings.sort(key=lambda f: (order[f["severity"]], f["file"], f["line"]))

        ai_complete = isinstance(reviewer, llm.InfronReviewer) and {"overview", "files", "verify"} <= set(getattr(reviewer, "used", {}))
        scores = scoring.score(facts, findings, ai_complete)
        ready = scoring.readiness(facts, findings)

        meta = snap.meta
        contributors = meta.get("contributors") or []
        total_commits = sum(c["commits"] for c in contributors) or 0
        top_share = round(contributors[0]["commits"] / total_commits, 2) if total_commits else None
        flags = []
        if meta.get("fork"):
            flags.append("Репозиторий — форк чужого проекта")
        if snap.url is None:
            flags.append("Загружен архивом: история коммитов недоступна")
        elif top_share is not None and top_share < AUTHOR_SHARE_WARN and len(contributors) > 1:
            flags.append("Больше половины коммитов сделали разные авторы")
        if facts["injections"]:
            flags.append("В коде есть попытки повлиять на AI-оценку")

        await _set(maker, review_id, stage="Пишем отчёт", progress=92)
        async with maker() as session:
            orders = await similar_orders(session, f"{overview['purpose']} {overview['summary']} {' '.join(facts['frameworks'])}")
        brief = {
            "name": snap.name,
            "purpose": overview["purpose"],
            "summary": overview["summary"],
            "stack": facts["frameworks"] or [l["name"] for l in facts["languages"][:3]],
            "scores": scores,
            "topFindings": [{k: f[k] for k in ("severity", "category", "title", "file", "line")} for f in findings[:8]],
            "readiness": ready,
            "strengths": [x["text"] for x in overview["strengths"]],
            "flags": flags,
        }
        text = await get_ai().code_report(brief)

        report = {
            "passport": {
                "name": snap.name,
                "url": snap.url,
                "commit": snap.commit,
                "description": meta.get("description"),
                "languages": facts["languages"][:8],
                "frameworks": facts["frameworks"],
                "linesOfCode": facts["linesOfCode"],
                "sourceLines": facts["sourceLines"],
                "testLines": facts["testLines"],
                "files": facts["files"],
                "dependencies": len(facts["dependencies"]),
                "createdAt": meta.get("createdAt"),
                "lastCommitAt": meta.get("lastCommitAt") or meta.get("pushedAt"),
                "stars": meta.get("stars"),
                "license": meta.get("license") or (facts["license"] or None),
            },
            "summary": {
                "purpose": overview["purpose"],
                "overview": overview["summary"],
                "architecture": overview["architecture"],
                "modules": overview["modules"],
                "businessSummary": text["businessSummary"],
            },
            "scores": scores,
            "strengths": overview["strengths"],
            "findings": [{k: v for k, v in f.items() if k != "source"} for f in findings],
            "security": {
                "secrets": facts["secrets"],
                "vulnerabilities": facts["vulnerabilities"] or [],
                "vulnerabilityCheck": "done" if facts["vulnerabilities"] is not None else ("skipped" if not s.OSV_ENABLED else "failed"),
            },
            "hotspots": facts["complexity"]["hotspots"][:5],
            "metrics": {
                "testRatio": facts["testRatio"],
                "avgComplexity": facts["complexity"]["avgComplexity"],
                "complexFunctionsShare": facts["complexity"]["complexShare"],
                "duplication": facts["duplication"],
                "todoCount": facts["todoCount"],
            },
            "techDebtHours": round(sum(f["effortHours"] for f in findings), 1),
            "productionReadiness": ready,
            "authenticity": {
                "fork": bool(meta.get("fork")),
                "contributors": contributors[:10],
                "topContributorShare": top_share,
                "injectionAttempts": facts["injections"],
                "flags": flags,
            },
            "platform": {"expertise": overview["expertise"], "similarOrders": orders},
            "recommendations": text["recommendations"],
            "models": {**getattr(reviewer, "used", {}), "text": get_ai().name, "reviewer": reviewer.name},
        }
        async with maker() as session:
            current = await session.get(m.CodeReview, review_id)
            purpose, pilot_id = current.purpose, current.pilot_id
            if purpose == "deliverable" and pilot_id:
                # A work result: does it close the task the entrepreneur described?
                pilot = await session.get(m.Pilot, pilot_id)
                task = await session.get(m.Task, pilot.task_id) if pilot else None
                if task:
                    from app.services.ai import TaskText

                    described = f"{overview['purpose']}\n{overview['summary']}\n{text['businessSummary']}\n" + "\n".join(
                        x["text"] for x in overview["strengths"]
                    )
                    report["taskFit"] = await get_ai().demo_review(TaskText.of(task), pilot.kpi, described, None)
        if purpose == "deliverable":
            await _set(maker, review_id, status="done", stage="Готово", progress=100, report=report,
                       overall_score=scores["overall"], level=scores["level"], finished_at=clock.now())
            return
        await _set(maker, review_id, stage="Обновляем компетенции", progress=96)

        # A finished review counts as evidence for the developer's expertise. "done" and the
        # recompute share one transaction: a client that sees "done" and recomputes on its own
        # must not run in parallel with this recompute (both would re-insert the categories).
        from app.services import expertise

        async with maker() as session:
            review = await session.get(m.CodeReview, review_id)
            for k, v in dict(
                status="done", stage="Готово", progress=100, report=report,
                overall_score=scores["overall"], level=scores["level"], finished_at=clock.now(),
            ).items():
                setattr(review, k, v)
            await session.flush()
            profile = await session.get(m.DeveloperProfile, review.developer_id)
            await session.refresh(profile, ["proofs", "categories"])
            await expertise.recompute(session, profile)
            await session.commit()
    except fetch.FetchError as e:
        await _set(maker, review_id, status="failed", stage="Ошибка", error_code=e.code, error=e.message, finished_at=clock.now())
    except Exception as e:  # never leave a review hanging
        log.exception("code review %s failed", review_id)
        await _set(maker, review_id, status="failed", stage="Ошибка", error_code="review_failed", error=f"Внутренняя ошибка: {type(e).__name__}", finished_at=clock.now())
