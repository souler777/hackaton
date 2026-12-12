"""Keyword classifier: which department should answer a lead, and how urgent it is.

Deliberately simple and explainable: every decision lists the words that matched,
so an operator can see why a lead went where it went and fix the dictionary.
"""

from __future__ import annotations

import re
from collections.abc import Iterable

from app.models import Classification, Department, Priority

# Stems, not full words: Russian inflection makes «доставка/доставки/доставку» one stem.
DICTIONARY: dict[Department, tuple[str, ...]] = {
    Department.sales: ("цен", "стоимост", "тариф", "коммерческ", "предложени", "договор", "расчёт", "расчет", "скидк"),
    Department.logistics: ("доставк", "отгрузк", "маршрут", "склад", "забор", "перевозк", "машин", "водител", "трек"),
    Department.claims: ("претензи", "жалоб", "повреж", "брак", "недостач", "потерял", "компенсац", "вернит"),
    Department.billing: ("счёт", "счет", "оплат", "акт", "сверк", "платеж", "платёж", "закрывающ", "возврат денег"),
    Department.support: ("пароль", "личный кабинет", "не работает", "ошибка", "доступ", "приложени"),
}

URGENT = ("срочно", "сегодня", "немедленно", "горит", "простаивает", "штраф", "asap")
LOW = ("когда будет удобно", "не срочно", "на будущее", "просто интересно")

_WORD = re.compile(r"[a-zа-яё0-9]+", re.IGNORECASE)


def normalize(text: str) -> str:
    return " ".join(_WORD.findall(text.lower().replace("ё", "е")))


def _hits(text: str, stems: Iterable[str]) -> list[str]:
    found = []
    for stem in stems:
        stem_norm = stem.replace("ё", "е")
        if stem_norm in text:
            found.append(stem)
    return found


def priority_of(text: str) -> Priority:
    norm = normalize(text)
    # Low phrases first: «не срочно» contains «срочно».
    if _hits(norm, LOW):
        return Priority.low
    if _hits(norm, URGENT):
        return Priority.high
    return Priority.normal


def classify(text: str) -> Classification:
    """Pick the department with most matched stems; support is the fallback."""
    norm = normalize(text)
    scored: list[tuple[int, Department, list[str]]] = []
    for department, stems in DICTIONARY.items():
        hits = _hits(norm, stems)
        if hits:
            scored.append((len(hits), department, hits))

    if not scored:
        return Classification(department=Department.support, confidence=0.2, priority=priority_of(text), matched=[])

    scored.sort(key=lambda item: item[0], reverse=True)
    best_count, best_department, best_hits = scored[0]
    total = sum(count for count, _, _ in scored)
    # Confidence: share of the winning department among all hits, damped for single-word matches.
    confidence = best_count / total
    if best_count == 1:
        confidence *= 0.8
    return Classification(
        department=best_department,
        confidence=round(confidence, 2),
        priority=priority_of(text),
        matched=best_hits,
    )
