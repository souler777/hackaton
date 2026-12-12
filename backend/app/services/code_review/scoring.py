"""Scores are computed here from facts and verified findings — the model never sets a number."""

from __future__ import annotations

DIMENSIONS = [
    ("architecture", "Архитектура", 20),
    ("codeQuality", "Качество кода", 20),
    ("reliability", "Надёжность и тесты", 15),
    ("security", "Безопасность", 15),
    ("maintainability", "Поддерживаемость", 10),
    ("performance", "Производительность", 5),
    ("documentation", "Документация", 5),
    ("devops", "DevOps и готовность к продакшену", 10),
]
# Penalty per finding: verified / could not be verified (verifier unavailable).
PENALTY = {"critical": (15, 6), "major": (6, 2), "minor": (2, 1)}


def _clamp(x: float) -> int:
    return int(round(max(0, min(100, x))))


def base_scores(f: dict) -> dict[str, float]:
    c = f["complexity"]
    vulns = f.get("vulnerabilities") or []
    readme = f["readmeChars"]
    return {
        "architecture": 75,
        "codeQuality": 80 + 5 * f["lintConfig"] + 5 * f["typeConfig"] - min(15, f["duplication"] * 100),
        "reliability": (45 + min(45, f["testRatio"] * 150) if f["testLines"] else 20) + 10 * f["ci"],
        "security": 95 - min(50, 25 * len(f["secrets"])) - min(40, 8 * len(vulns)) - 20 * bool(f["injections"]),
        "maintainability": 92
        - min(30, c["complexShare"] * 300)
        - min(20, c["longShare"] * 200)
        - (min(15, (c["avgComplexity"] - 4) * 3) if c["avgComplexity"] > 4 else 0)
        - (5 if f["todoCount"] > 20 else 0),
        "performance": 85,
        "documentation": (20 if readme == 0 else 45 if readme < 500 else 65 if readme < 1500 else 80)
        + 5 * (f["readmeSections"] >= 3) + 10 * f["license"] + 5 * f["envExample"],
        "devops": 15 + 30 * f["docker"] + 30 * f["ci"] + 10 * f["envExample"] + 10 * f["lintConfig"] + 5 * bool(f.get("hasLockfile")),
    }


def score(facts: dict, findings: list[dict], ai_complete: bool) -> dict:
    raw = base_scores(facts)
    minor_spent: dict[str, float] = {}
    for fd in findings:
        verified, unverified = PENALTY[fd["severity"]]
        p = verified if fd["verified"] is True else unverified
        if fd["severity"] == "minor":
            spent = minor_spent.get(fd["category"], 0)
            p = min(p, max(0, 20 - spent))
            minor_spent[fd["category"]] = spent + p
        raw[fd["category"]] -= p

    dims = [{"key": k, "title": t, "weight": w, "score": _clamp(raw[k])} for k, t, w in DIMENSIONS]
    overall = _clamp(sum(d["score"] * d["weight"] for d in dims) / sum(w for _, _, w in DIMENSIONS))
    src = facts["sourceLines"]
    if overall >= 80 and src >= 2000:
        level = "senior"
    elif overall >= 60:
        level = "middle"
    else:
        level = "junior"
    if src < 300:
        confidence = "low"
    elif ai_complete and src >= 500:
        confidence = "high"
    else:
        confidence = "medium"
    return {"overall": overall, "level": level, "confidence": confidence, "dimensions": dims}


def readiness(facts: dict, findings: list[dict]) -> list[dict]:
    critical = any(f["severity"] == "critical" for f in findings)
    return [
        {"item": "Автотесты", "ok": facts["testLines"] > 0},
        {"item": "CI (автосборка и проверки)", "ok": facts["ci"]},
        {"item": "Docker / контейнеризация", "ok": facts["docker"]},
        {"item": "Пример конфигурации (.env.example)", "ok": facts["envExample"]},
        {"item": "README с инструкцией", "ok": facts["readmeChars"] >= 500},
        {"item": "Лицензия", "ok": facts["license"]},
        {"item": "Линтер / форматтер", "ok": facts["lintConfig"]},
        {"item": "Нет секретов в коде", "ok": not facts["secrets"]},
        {"item": "Нет известных уязвимостей в зависимостях", "ok": not facts.get("vulnerabilities")},
        {"item": "Нет критических проблем", "ok": not critical},
    ]
