"""Cheap text helpers: tokens with crude Russian stemming, similarity, slugs, condition parsing."""

import re

_WORD = re.compile(r"[a-zа-яё0-9]+", re.IGNORECASE)
_STOP = {
    "для", "что", "как", "это", "или", "при", "без", "под", "над", "все", "его", "так", "они",
    "the", "and", "for", "with", "наш", "наши", "нам", "нас", "чтобы", "есть", "нет", "только",
    "очень", "уже", "еще", "ещё", "день", "дней", "часа", "часов", "задача", "задачи", "хотим",
}
_STEM_LEN = 5

_TRANSLIT = str.maketrans(
    {
        "а": "a", "б": "b", "в": "v", "г": "g", "д": "d", "е": "e", "ё": "e", "ж": "zh", "з": "z",
        "и": "i", "й": "y", "к": "k", "л": "l", "м": "m", "н": "n", "о": "o", "п": "p", "р": "r",
        "с": "s", "т": "t", "у": "u", "ф": "f", "х": "h", "ц": "c", "ч": "ch", "ш": "sh", "щ": "sch",
        "ъ": "", "ы": "y", "ь": "", "э": "e", "ю": "yu", "я": "ya",
    }
)


def words(text: str) -> list[str]:
    return [w.lower() for w in _WORD.findall(text or "")]


def stems(text: str) -> set[str]:
    """Meaningful word stems: lowercase, no stop words, cut to 5 chars so word forms match."""
    out: set[str] = set()
    for w in words(text):
        if len(w) < 3 or w in _STOP or w.isdigit():
            continue
        out.add(stem(w))
    return out


def stem(w: str) -> str:
    """Crude Russian stemming: long words keep 5 letters, short ones 4 (линия/линии → лини)."""
    return w[:_STEM_LEN] if len(w) >= 7 else w[:4]


def similarity(a: str, b: str) -> float:
    """Jaccard similarity of stems, 0..1."""
    sa, sb = stems(a), stems(b)
    if not sa or not sb:
        return 0.0
    return len(sa & sb) / len(sa | sb)


def closeness(a: str, b: str) -> float:
    """Overlap coefficient of stems, 0..1 — fair when texts differ in length (task vs proof)."""
    sa, sb = stems(a), stems(b)
    if not sa or not sb:
        return 0.0
    return len(sa & sb) / min(len(sa), len(sb))


def overlap(a: set[str], b: set[str]) -> float:
    """Share of `b` covered by `a`, 0..1."""
    return len(a & b) / len(b) if b else 0.0


def matches_keyword(text_stems: set[str], keyword: str) -> bool:
    kw = keyword.lower()
    return any(s.startswith(kw[:_STEM_LEN]) or kw.startswith(s) and len(s) >= 4 for s in text_stems)


def slug(text: str, limit: int = 60) -> str:
    base = "-".join(sorted(stems(text)))[:limit].strip("-")
    return base.translate(_TRANSLIT) or "pain"


def normalize_industry(industry: str) -> str:
    return " ".join(words(industry)) or "general"


def has_number(text: str) -> bool:
    return bool(re.search(r"\d", text or ""))


_BUDGET = re.compile(
    r"(?:бюджет\w*\s*(?:до|около|~)?\s*)?(\d[\d\s.,]*)\s*(тыс\.?|т\.р\.?|k|к|млн|₽|руб\w*)",
    re.IGNORECASE,
)
_DEADLINE = re.compile(r"(\d+)\s*(дн\w*|день|недел\w*|нед\.?|месяц\w*|мес\.?)", re.IGNORECASE)


def parse_budget(text: str) -> str:
    m = _BUDGET.search(text or "")
    if not m:
        return "по договорённости"
    amount = re.sub(r"[\s]", "", m.group(1)).rstrip(".,")
    unit = m.group(2).lower()
    try:
        value = float(amount.replace(",", "."))
    except ValueError:
        return "по договорённости"
    if unit.startswith(("тыс", "т.р", "k", "к")):
        value *= 1000
    elif unit.startswith("млн"):
        value *= 1_000_000
    return f"{int(value):,} ₽".replace(",", " ")


def parse_deadline(text: str) -> str:
    m = _DEADLINE.search(text or "")
    if not m:
        return "по договорённости"
    n, unit = int(m.group(1)), m.group(2).lower()
    if unit.startswith(("нед",)):
        return f"{n} {_plural(n, 'неделя', 'недели', 'недель')}"
    if unit.startswith("мес"):
        return f"{n} {_plural(n, 'месяц', 'месяца', 'месяцев')}"
    return f"{n} {_plural(n, 'день', 'дня', 'дней')}"


def _plural(n: int, one: str, few: str, many: str) -> str:
    if n % 10 == 1 and n % 100 != 11:
        return one
    if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14:
        return few
    return many
