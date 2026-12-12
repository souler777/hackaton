"""AI layer. Only the backend talks to the model (docs/architecture.md → AI).

MockAi: deterministic rules, used by default and as the fallback.
InfronAi: OpenAI-compatible Infron API; any failure falls back to MockAi, so AI never breaks a flow.
Hard product rules (KPI required, key granting) stay in services, never in the model.
"""

from __future__ import annotations

import json
import logging
import re
from dataclasses import dataclass
from functools import lru_cache
from typing import Any

import httpx

from app.core.config import get_settings
from app.services import text as tx
from app.services.ai_dictionaries import CATEGORY_KEYWORDS, CLARIFYING_QUESTIONS, TECH_TO_BUSINESS

log = logging.getLogger("app.ai")


@dataclass
class TaskText:
    title: str = ""
    industry: str = ""
    pain: str = ""
    constraints: str = ""
    expected_result: str = ""
    kpi: str = ""

    @classmethod
    def of(cls, t: Any) -> "TaskText":
        return cls(t.title, t.industry, t.pain, t.constraints, t.expected_result, t.kpi)

    def joined(self) -> str:
        return " ".join([self.title, self.industry, self.pain, self.constraints, self.expected_result, self.kpi])


@dataclass
class Evidence:
    id: str
    text: str
    confirmed_pilot: bool = False


# ------------------------------------------------------------------ mock


class MockAi:
    name = "mock"

    async def review_task(self, t: TaskText) -> dict:
        flags: list[str] = []
        hints: list[str] = []
        if not t.pain.strip():
            flags.append("не описана боль")
            hints.append("Добавьте конкретную боль бизнеса.")
        elif not tx.has_number(t.pain):
            hints.append("Сделайте боль измеримой: часы, деньги, доля ошибок.")
        if not t.kpi.strip():
            flags.append("не задан KPI")
            hints.append("Без KPI нельзя подтвердить пилот и выдать ключ.")
        elif not tx.has_number(t.kpi):
            flags.append("KPI без числа")
            hints.append("Сделайте KPI измеримым числом: порог и выборка.")
        if not t.constraints.strip():
            flags.append("нет ограничений")
            hints.append("Укажите интеграции, срок или требования к данным.")
        if not t.expected_result.strip():
            flags.append("нет условий пилота")
            hints.append("Зафиксируйте срок, бюджет и артефакт на выходе.")
        else:
            deadline = tx.parse_deadline(t.expected_result)
            m = re.match(r"(\d+) (день|дня|дней)", deadline)
            heavy = tx.stems(t.constraints) & {"интег", "crm", "битри", "1с", "erp"}
            if m and int(m.group(1)) <= 2 and heavy:
                flags.append("сжатые сроки для интеграции")
                hints.append("Интеграция за 1–2 дня маловероятна: увеличьте срок или сузьте пилот.")
        if not t.industry.strip():
            hints.append("Укажите отрасль — по ней ищем похожие подтверждённые пилоты.")

        unrealistic = "не задан KPI" in flags or ("не описана боль" in flags and "нет ограничений" in flags)
        if unrealistic:
            hints.append("Вердикт: ТЗ пока нереалистично для публикации.")
        quality = max(0, 100 - 18 * len(flags) - (8 if not tx.has_number(t.pain) else 0))
        return {"aiFlags": flags, "unrealistic": unrealistic, "hints": hints, "qualityScore": quality}

    async def extract_task(self, raw: str, filename: str) -> dict:
        lines = [ln.strip() for ln in raw.splitlines() if ln.strip()]

        def labeled(*labels: str) -> str:
            pat = re.compile(rf"^(?:{'|'.join(labels)})\w*\s*[:—-]\s*(.+)$", re.IGNORECASE)
            for ln in lines:
                mm = pat.match(ln)
                if mm:
                    return mm.group(1).strip()
            return ""

        stem = re.sub(r"\.[a-z0-9]+$", "", filename, flags=re.IGNORECASE)
        title = labeled("назван", "задач", "проблем", "title") or (lines[0][:120] if lines else stem)
        return {
            "title": title[:1000] or f"ТЗ из файла: {filename}",
            "industry": labeled("отрасл", "сфер", "industry")[:200],
            "pain": labeled("бол", "pain") or " ".join(lines[1:6])[:1000],
            "constraints": labeled("огранич", "constraint"),
            "expectedResult": labeled("услови", "срок", "бюджет", "результат"),
            "kpi": labeled("kpi", "метрик", "критери"),
        }

    async def role_swap_verdict(self, t: TaskText, side: str, answers: list[str]) -> tuple[bool, str]:
        filled = [a.strip() for a in answers if a and a.strip()]
        if len(filled) < 2:
            return False, "Нужно ответить минимум на два вопроса."
        if sum(len(a) for a in filled) / len(filled) < 20:
            return False, "Ответы слишком короткие — так не видно понимания задачи."
        task_stems = tx.stems(t.joined())
        answer_stems = tx.stems(" ".join(filled))
        if not answer_stems & task_stems:
            return False, "Ответы не касаются этой боли и её KPI."
        if side == "entrepreneur_as_developer" and not (tx.has_number(" ".join(filled)) or answer_stems & tx.stems(t.kpi)):
            return False, "Как исполнитель вы не описали, чем измерите результат."
        return True, "Стороны понимают задачу и критерий успеха."

    async def map_expertise(self, evidence: list[Evidence]) -> list[dict]:
        found: dict[str, list[str]] = {}
        for ev in evidence:
            ev_stems = tx.stems(ev.text)
            for name, keywords in CATEGORY_KEYWORDS.items():
                if any(tx.matches_keyword(ev_stems, kw) for kw in keywords):
                    found.setdefault(name, []).append(ev.id)
        return [
            {"name": name, "evidenceIds": ids, "rationale": "Совпадение по ключевым словам доказательств."}
            for name, ids in found.items()
        ]

    async def demo_review(self, t: TaskText, kpi: str, demo_text: str, demo_url: str | None) -> dict:
        if not demo_text.strip():
            return {
                "coveragePercent": 0,
                "strengths": [],
                "gaps": ["Нужен текст демо: метрики, что сделано, на каких данных. Ссылку AI не открывает."],
                "summary": "Недостаточно данных для разбора демо.",
            }
        target_words = {w[:5]: w for w in tx.words(f"{kpi} {t.pain} {t.expected_result}") if len(w) >= 4}
        target_words = {k: v for k, v in target_words.items() if k in tx.stems(" ".join(target_words.values()))}
        demo_stems = tx.stems(demo_text)
        covered = [w for s, w in target_words.items() if s in demo_stems]
        missing = [w for s, w in target_words.items() if s not in demo_stems]
        kpi_numbers = set(re.findall(r"\d+(?:[.,]\d+)?", kpi))
        demo_numbers = set(re.findall(r"\d+(?:[.,]\d+)?", demo_text))
        numbers_hit = bool(kpi_numbers & demo_numbers) or (bool(demo_numbers) and not kpi_numbers)
        ratio = len(covered) / len(target_words) if target_words else 0.0
        coverage = round(min(100.0, ratio * 75 + (25 if numbers_hit else 0)))
        gaps = [f"Не раскрыто: {w}" for w in missing[:5]]
        if not numbers_hit:
            gaps.insert(0, "Нет цифр, которыми проверяется KPI.")
        return {
            "coveragePercent": coverage,
            "strengths": [f"Есть по теме: {w}" for w in covered[:5]] + (["Приведены цифры по KPI."] if numbers_hit else []),
            "gaps": gaps,
            "summary": f"Демо закрывает боль примерно на {coverage}%.",
        }

    async def clarifying_questions(self, t: TaskText) -> list[str]:
        groups = ["data", "process"]
        if not tx.has_number(t.kpi):
            groups.insert(0, "kpi")
        constraint_stems = tx.stems(t.constraints)
        if constraint_stems & {"интег", "crm", "битри", "api", "1с", "erp"}:
            groups.append("integration")
        if not t.constraints.strip() or not t.expected_result.strip():
            groups.append("constraints")
        groups.append("acceptance")
        questions = [q for g in groups for q in CLARIFYING_QUESTIONS[g]]
        return list(dict.fromkeys(questions))[:12]

    async def translate(self, text: str, direction: str) -> str:
        pairs = TECH_TO_BUSINESS if direction == "tech_to_business" else [(b, a) for a, b in TECH_TO_BUSINESS]
        out = text
        for src, dst in sorted(pairs, key=lambda p: -len(p[0])):
            out = re.sub(rf"(?<![\w-]){re.escape(src)}(?![\w-])", dst, out, flags=re.IGNORECASE)
        return out

    async def task_rewrite(self, t: TaskText) -> list[dict]:
        out: list[dict] = []
        industry = t.industry or "вашей отрасли"
        if not tx.has_number(t.kpi):
            out.append({
                "field": "kpi",
                "suggestion": f"Доля верно обработанных кейсов ≥ 80% на 50 реальных примерах из {industry} за 7 дней",
                "reason": "KPI должен содержать порог, выборку и срок — иначе пилот не подтвердить.",
            })
        if not tx.has_number(t.pain):
            out.append({
                "field": "pain",
                "suggestion": f"{t.pain or 'Ручная операция'}: сейчас занимает N часов в неделю / стоит N ₽ в месяц",
                "reason": "Измеримая боль помогает подобрать исполнителя с похожим подтверждённым эффектом.",
            })
        if not t.constraints.strip():
            out.append({
                "field": "constraints",
                "suggestion": "Данные хранятся в РФ; без остановки текущих систем; доступ к выгрузке за 3 месяца",
                "reason": "Ограничения отсекают нереалистичные решения до старта.",
            })
        if not t.expected_result.strip():
            out.append({
                "field": "expectedResult",
                "suggestion": "Пилот 2 недели, бюджет до 150 тыс. ₽, на выходе — рабочий прототип и отчёт по KPI",
                "reason": "Срок, бюджет и артефакт снижают риск для обеих сторон.",
            })
        return out

    async def pilot_weekly(self, t: TaskText, pilot_status: str, days_running: int, kpi: str) -> dict:
        status_text = {
            "active": "в работе",
            "awaiting_confirm": "ждёт вашего подтверждения KPI",
            "confirmed": "подтверждён",
            "failed": "не подтверждён",
        }.get(pilot_status, pilot_status)
        ask = ["Какие промежуточные цифры по KPI есть на сегодня?", "Что блокирует работу и чем вы можете помочь?"]
        if pilot_status == "awaiting_confirm":
            ask = ["Проверьте KPI на своей выборке и подтвердите или отклоните результат."]
        return {
            "summary": f"Пилот «{t.title}» {status_text}, идёт {days_running} дн. Целевой KPI: {kpi or 'не задан'}.",
            "askNext": ask,
        }


    async def code_report(self, brief: dict) -> dict:
        """Plain-language text of a code review (for everyone who opens the developer's profile)."""
        sc = brief["scores"]
        level = {"senior": "уровня senior", "middle": "уровня middle", "junior": "начального уровня"}[sc["level"]]
        weak = sorted(sc["dimensions"], key=lambda d: d["score"])[:2]
        strong = sorted(sc["dimensions"], key=lambda d: -d["score"])[:2]
        summary = (
            f"{brief.get('purpose') or 'Проект'} Общая оценка — {sc['overall']}/100, это работа {level}. "
            f"Сильнее всего: {', '.join(d['title'].lower() for d in strong)}. "
            f"Слабее всего: {', '.join(d['title'].lower() for d in weak)}."
        )
        recs = [f"{f['title']} ({f['file']}:{f['line']})" for f in brief["topFindings"][:3]]
        recs += [f"Добавить: {r['item'].lower()}" for r in brief["readiness"] if not r["ok"]][: 5 - len(recs)]
        return {"businessSummary": summary, "recommendations": recs[:5]}


# ------------------------------------------------------------------ Infron


class InfronAi(MockAi):
    name = "infron"

    def __init__(self) -> None:
        s = get_settings()
        self.model = s.INFRON_MODEL
        self.client = httpx.AsyncClient(
            base_url=s.INFRON_BASE_URL,
            timeout=s.INFRON_TIMEOUT_SECONDS,
            headers={
                "Authorization": f"Bearer {s.INFRON_API_KEY}",
                # Cloudflare in front of Infron rejects default library agents (error 1010).
                "User-Agent": "curl/8.9.1",
                "Accept": "application/json",
            },
        )

    async def _json(self, system: str, user: str) -> Any | None:
        payload = {
            "model": self.model,
            "temperature": 0.2,
            "max_tokens": 1500,
            "messages": [
                {"role": "system", "content": system + " Отвечай только валидным JSON без пояснений."},
                {"role": "user", "content": user},
            ],
        }
        try:
            r = await self.client.post("/chat/completions", json=payload)
            r.raise_for_status()
            content = r.json()["choices"][0]["message"]["content"] or ""
            mm = re.search(r"(\{.*\}|\[.*\])", content, re.DOTALL)
            return json.loads(mm.group(1)) if mm else None
        except Exception as e:  # network, HTTP, parse — all fall back to the mock
            log.warning("infron call failed, falling back to mock: %s", e)
            return None

    @staticmethod
    def _task_block(t: TaskText) -> str:
        return (
            f"Название: {t.title}\nОтрасль: {t.industry}\nБоль: {t.pain}\nОграничения: {t.constraints}\n"
            f"KPI: {t.kpi}\nУсловия пилота: {t.expected_result}"
        )

    async def review_task(self, t: TaskText) -> dict:
        base = await super().review_task(t)
        data = await self._json(
            "Ты проверяешь ТЗ на AI-пилот для бизнеса: полнота, измеримость KPI, реалистичность сроков и бюджета, противоречия.",
            self._task_block(t)
            + '\nВерни {"aiFlags": [короткие замечания], "unrealistic": bool, "hints": [советы], "qualityScore": 0-100}',
        )
        if not isinstance(data, dict):
            return base
        flags = list(dict.fromkeys(base["aiFlags"] + [str(f) for f in data.get("aiFlags", [])][:6]))
        hints = list(dict.fromkeys([str(h) for h in data.get("hints", [])][:6] + base["hints"]))
        return {
            "aiFlags": flags,
            # Hard rule from the mock (no KPI → unrealistic) always wins.
            "unrealistic": base["unrealistic"] or bool(data.get("unrealistic")),
            "hints": hints,
            "qualityScore": int(data.get("qualityScore", base["qualityScore"]) or 0),
        }

    async def extract_task(self, raw: str, filename: str) -> dict:
        base = await super().extract_task(raw, filename)
        data = await self._json(
            "Извлеки поля ТЗ из текста документа.",
            raw[:12000]
            + '\nВерни {"title","industry","pain","constraints","expectedResult","kpi"} строками; пустая строка, если нет.',
        )
        if not isinstance(data, dict):
            return base
        return {k: (str(data.get(k) or "") or base[k]) for k in base}

    async def role_swap_verdict(self, t: TaskText, side: str, answers: list[str]) -> tuple[bool, str]:
        ok, note = await super().role_swap_verdict(t, side, answers)
        if not ok:
            return ok, note
        who = "заказчик отвечает как исполнитель" if side == "entrepreneur_as_developer" else "разработчик отвечает как владелец бизнеса"
        data = await self._json(
            "Рокировка перед пилотом: проверь, понимает ли сторона задачу с позиции другой стороны.",
            f"{self._task_block(t)}\nРежим: {who}\nОтветы:\n"
            + "\n".join(f"- {a}" for a in answers)
            + '\nВерни {"passed": bool, "note": "одно предложение"}',
        )
        if not isinstance(data, dict) or "passed" not in data:
            return ok, note
        return bool(data["passed"]), str(data.get("note") or note)

    async def map_expertise(self, evidence: list[Evidence]) -> list[dict]:
        base = await super().map_expertise(evidence)
        if not evidence:
            return base
        names = list(CATEGORY_KEYWORDS)
        data = await self._json(
            "Сопоставь доказательства разработчика с категориями экспертизы. Не выдумывай доказательства.",
            "Категории: " + ", ".join(names) + "\nДоказательства:\n"
            + "\n".join(f"{e.id}: {e.text[:300]}" for e in evidence)
            + '\nВерни [{"name": категория из списка, "evidenceIds": [id], "rationale": "кратко"}]',
        )
        if not isinstance(data, list):
            return base
        valid_ids = {e.id for e in evidence}
        out = []
        for item in data:
            if not isinstance(item, dict) or item.get("name") not in names:
                continue
            ids = [i for i in item.get("evidenceIds", []) if i in valid_ids]
            if ids:
                out.append({"name": item["name"], "evidenceIds": ids, "rationale": str(item.get("rationale", ""))[:500]})
        return out or base

    async def demo_review(self, t: TaskText, kpi: str, demo_text: str, demo_url: str | None) -> dict:
        base = await super().demo_review(t, kpi, demo_text, demo_url)
        if not demo_text.strip():
            return base
        data = await self._json(
            "Оцени, насколько демо закрывает боль и KPI пилота. Будь строгим, опирайся на цифры.",
            f"{self._task_block(t)}\nKPI пилота: {kpi}\nДемо:\n{demo_text[:8000]}"
            + '\nВерни {"coveragePercent": 0-100, "strengths": [], "gaps": [], "summary": ""}',
        )
        if not isinstance(data, dict) or "coveragePercent" not in data:
            return base
        return {
            "coveragePercent": max(0.0, min(100.0, float(data["coveragePercent"]))),
            "strengths": [str(x) for x in data.get("strengths", [])][:8],
            "gaps": [str(x) for x in data.get("gaps", [])][:8],
            "summary": str(data.get("summary") or base["summary"]),
        }

    async def clarifying_questions(self, t: TaskText) -> list[str]:
        data = await self._json(
            "Ты разработчик перед пилотом. Составь полный пакет уточняющих вопросов заказчику по этому ТЗ.",
            self._task_block(t) + '\nВерни {"questions": [8-12 вопросов]}',
        )
        if isinstance(data, dict) and isinstance(data.get("questions"), list) and data["questions"]:
            return [str(q) for q in data["questions"]][:12]
        return await super().clarifying_questions(t)

    async def translate(self, text: str, direction: str) -> str:
        task = "Перепиши технический текст простым языком бизнеса." if direction == "tech_to_business" else "Перепиши бизнес-формулировку точным техническим языком для разработчика."
        data = await self._json(task, text[:6000] + '\nВерни {"text": "..."}')
        if isinstance(data, dict) and data.get("text"):
            return str(data["text"])
        return await super().translate(text, direction)

    async def task_rewrite(self, t: TaskText) -> list[dict]:
        data = await self._json(
            "Предложи правки ТЗ: измеримая боль, KPI с порогом и выборкой, ограничения, условия пилота.",
            self._task_block(t)
            + '\nВерни {"suggestions": [{"field": "pain|constraints|kpi|expectedResult|title", "suggestion": "", "reason": ""}]}',
        )
        if isinstance(data, dict) and isinstance(data.get("suggestions"), list):
            out = [
                {"field": str(x.get("field", "")), "suggestion": str(x.get("suggestion", "")), "reason": str(x.get("reason", ""))}
                for x in data["suggestions"]
                if isinstance(x, dict) and x.get("suggestion")
            ]
            if out:
                return out[:6]
        return await super().task_rewrite(t)

    async def pilot_weekly(self, t: TaskText, pilot_status: str, days_running: int, kpi: str) -> dict:
        base = await super().pilot_weekly(t, pilot_status, days_running, kpi)
        data = await self._json(
            "Сделай короткую недельную сводку по пилоту для владельца бизнеса.",
            f"{self._task_block(t)}\nСтатус: {pilot_status}\nДней в работе: {days_running}\nKPI: {kpi}"
            + '\nВерни {"summary": "", "askNext": ["что спросить у исполнителя"]}',
        )
        if isinstance(data, dict) and data.get("summary"):
            return {"summary": str(data["summary"]), "askNext": [str(x) for x in data.get("askNext", [])][:5] or base["askNext"]}
        return base


    async def code_report(self, brief: dict) -> dict:
        base = await super().code_report(brief)
        data = await self._json(
            "Ты пишешь итог технического ревью проекта разработчика для заказчиков-предпринимателей. "
            "Простым языком, без жаргона, честно: можно ли доверить автору похожую задачу. Опирайся только на факты из данных.",
            json.dumps(brief, ensure_ascii=False)[:12000]
            + '\nВерни {"businessSummary": "4-6 предложений для бизнеса", "recommendations": ["5 конкретных шагов для автора проекта"]}',
        )
        if isinstance(data, dict) and data.get("businessSummary"):
            summary = data["businessSummary"]
            if isinstance(summary, str) and summary.strip().startswith("["):
                try:  # GigaChat sometimes puts a JSON list inside the string
                    summary = json.loads(summary)
                except ValueError:
                    summary = summary.strip("[]")
            if isinstance(summary, list):  # some models answer with a list of sentences
                summary = " ".join(str(x).strip().rstrip(".") + "." for x in summary if str(x).strip())
            recs = data.get("recommendations") or []
            recs = [re.sub(r"^\s*(?:\d+[.)]|[-•*])\s*", "", str(x)).strip() for x in (recs if isinstance(recs, list) else [recs])]
            recs = [r for r in recs if r][:5]
            return {"businessSummary": str(summary).strip()[:2000], "recommendations": recs or base["recommendations"]}
        return base


# ------------------------------------------------------------------ GigaChat


class GigaChatAi(InfronAi):
    """Text features through GigaChat (Sber). Same prompts as Infron; only the transport differs.
    On a GigaChat failure the call goes to Infron (if a key is set), then the mock."""

    name = "gigachat"

    def __init__(self) -> None:
        super().__init__()
        s = get_settings()
        self.has_infron = bool(s.INFRON_API_KEY)
        self.gc_model = s.GIGACHAT_MODEL
        verify: Any = s.GIGACHAT_CA_BUNDLE or True
        self.gc = httpx.AsyncClient(timeout=s.INFRON_TIMEOUT_SECONDS, verify=verify)
        self._token: str | None = None
        self._token_until = 0.0

    async def _access_token(self) -> str:
        import time
        import uuid

        if self._token and time.time() < self._token_until - 60:
            return self._token
        s = get_settings()
        r = await self.gc.post(
            s.GIGACHAT_OAUTH_URL,
            headers={
                "Authorization": f"Basic {s.GIGACHAT_AUTH_KEY}",
                "RqUID": str(uuid.uuid4()),
                "Content-Type": "application/x-www-form-urlencoded",
                "Accept": "application/json",
            },
            data={"scope": s.GIGACHAT_SCOPE},
        )
        r.raise_for_status()
        body = r.json()
        self._token = body["access_token"]
        expires = body.get("expires_at", 0)
        self._token_until = expires / 1000 if expires > 1e11 else (expires or time.time() + 1500)
        return self._token

    async def _json(self, system: str, user: str) -> Any | None:
        s = get_settings()
        try:
            token = await self._access_token()
            r = await self.gc.post(
                f"{s.GIGACHAT_BASE_URL}/chat/completions",
                headers={"Authorization": f"Bearer {token}", "Accept": "application/json"},
                json={
                    "model": self.gc_model,
                    "temperature": 0.2,
                    "max_tokens": 1500,
                    "messages": [
                        {"role": "system", "content": system + " Отвечай только валидным JSON без пояснений."},
                        {"role": "user", "content": user},
                    ],
                },
            )
            if r.status_code == 401:
                self._token = None
            r.raise_for_status()
            content = r.json()["choices"][0]["message"]["content"] or ""
            mm = re.search(r"(\{.*\}|\[.*\])", content, re.DOTALL)
            if mm:
                return json.loads(mm.group(1))
        except Exception as e:
            log.warning("gigachat call failed: %s", e)
        return await super()._json(system, user) if self.has_infron else None


@lru_cache
def get_ai() -> MockAi:
    s = get_settings()
    if s.AI_PROVIDER == "gigachat" and s.GIGACHAT_AUTH_KEY:
        return GigaChatAi()
    if s.AI_PROVIDER in ("infron", "gigachat") and s.INFRON_API_KEY:
        return InfronAi()
    return MockAi()
