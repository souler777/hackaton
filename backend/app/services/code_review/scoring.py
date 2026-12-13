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

    why = explain(facts, findings)
    dims = [
        {"key": k, "title": t, "weight": w, "score": _clamp(raw[k]), "verdict": verdict(_clamp(raw[k])), "explain": why[k]}
        for k, t, w in DIMENSIONS
    ]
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


MEANING = {
    "architecture": "Насколько удачно код разделён на части: легко ли его менять и развивать.",
    "codeQuality": "Аккуратность кода: единый стиль, проверка типов, нет копипасты.",
    "reliability": "Есть ли автотесты и автопроверки — от них зависит, сломается ли что-то при доработке.",
    "security": "Нет ли паролей и ключей в коде, уязвимых библиотек и других дыр.",
    "maintainability": "Сколько сил уйдёт у другого разработчика, чтобы разобраться и поддерживать проект.",
    "performance": "Нет ли мест, которые будут тормозить под нагрузкой.",
    "documentation": "Можно ли по README понять, что это и как запустить.",
    "devops": "Готовность к запуску на сервере: Docker, автосборка, пример настроек.",
}


def verdict(score: int) -> str:
    if score >= 80:
        return "хорошо"
    if score >= 60:
        return "нормально, есть замечания"
    if score >= 40:
        return "слабо"
    return "плохо"


def explain(f: dict, findings: list[dict]) -> dict[str, list[str]]:
    """Why each dimension got its score — plain sentences built from the facts, for people who do not read code."""
    c = f["complexity"]
    vulns = f.get("vulnerabilities") or []
    out: dict[str, list[str]] = {k: [MEANING[k]] for k, _, _ in DIMENSIONS}
    test_pct = round(f["testRatio"] * 100)
    out["reliability"].append(
        f"Тестов: {f['testLines']} строк — это {test_pct}% от объёма кода." if f["testLines"] else "Автотестов нет — ошибки ловятся только вручную."
    )
    out["reliability"].append("Настроена автосборка (CI)." if f["ci"] else "Автосборки (CI) нет.")
    out["codeQuality"].append("Есть линтер — стиль кода проверяется автоматически." if f["lintConfig"] else "Линтера нет — стиль не проверяется.")
    out["codeQuality"].append("Включена проверка типов." if f["typeConfig"] else "Проверки типов нет.")
    if f["duplication"] > 0.03:
        out["codeQuality"].append(f"Повторяющегося кода около {round(f['duplication'] * 100)}%.")
    out["security"].append(f"Найдено секретов в коде: {len(f['secrets'])}." if f["secrets"] else "Паролей и ключей в коде не найдено.")
    if f.get("vulnerabilities") is None:
        out["security"].append("Уязвимости библиотек проверить не удалось.")
    else:
        out["security"].append(f"Уязвимых библиотек: {len(vulns)}." if vulns else "Известных уязвимостей в библиотеках нет.")
    if f["injections"]:
        out["security"].append("В коде есть текст, который пытается повлиять на оценку AI.")
    out["maintainability"].append(
        f"Сложных функций — {round(c['complexShare'] * 100)}%, средняя сложность {c['avgComplexity']}."
    )
    if f["todoCount"]:
        out["maintainability"].append(f"Незакрытых пометок TODO: {f['todoCount']}.")
    readme = f["readmeChars"]
    out["documentation"].append(
        "README нет." if readme == 0 else f"README короткий ({readme} символов)." if readme < 500 else f"README подробный ({readme} символов)."
    )
    out["documentation"].append("Лицензия указана." if f["license"] else "Лицензии нет.")
    out["devops"].append(
        "Есть: " + ", ".join(x for x, ok in (("Docker", f["docker"]), ("CI", f["ci"]), ("пример настроек .env", f["envExample"]),
                                             ("lock-файл зависимостей", bool(f.get("hasLockfile")))) if ok) + "."
        if any((f["docker"], f["ci"], f["envExample"], f.get("hasLockfile")))
        else "Нет ни Docker, ни CI, ни примера настроек — запуск на сервере потребует ручной работы."
    )
    by_cat: dict[str, list[dict]] = {}
    for fd in findings:
        by_cat.setdefault(fd["category"], []).append(fd)
    for key, items in by_cat.items():
        if key not in out:
            continue
        crit = sum(1 for x in items if x["severity"] == "critical")
        major = sum(1 for x in items if x["severity"] == "major")
        minor = len(items) - crit - major
        parts = [p for p in (crit and f"критичных: {crit}", major and f"серьёзных: {major}", minor and f"мелких: {minor}") if p]
        out[key].append("Замечания AI — " + ", ".join(parts) + ". Подробности ниже.")
    if not by_cat.get("architecture"):
        out["architecture"].append("Серьёзных проблем в устройстве проекта AI не нашёл.")
    if not by_cat.get("performance"):
        out["performance"].append("Узких мест по скорости AI не нашёл.")
    return out
