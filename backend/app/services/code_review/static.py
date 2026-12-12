"""Deterministic facts about a snapshot — no AI, cannot be talked into a better score."""

from __future__ import annotations

import hashlib
import json
import re
import tomllib
from collections import Counter, defaultdict
from pathlib import PurePosixPath

import httpx
import lizard

from app.services.code_review.dictionaries import FRAMEWORKS, INJECTION_PATTERNS, LANGUAGES, SECRET_PATTERNS
from app.services.code_review.fetch import Snapshot

MARKUP = {"HTML", "CSS"}
TEST_PATH = re.compile(
    r"(^|/)(tests?|__tests__|spec|specs|e2e)(/|$)|(^|/)test_[^/]+\.py$|_test\.(py|go)$|\.(test|spec)\.[jt]sx?$|Tests?\.(java|kt|cs)$",
    re.IGNORECASE,
)
PLACEHOLDER = re.compile(r"your|xxx|example|changeme|change_me|placeholder|<|\$\{|dummy|sample|\*\*\*|test|fake|todo", re.IGNORECASE)
NOT_SECRET_NAME = re.compile(r"(url|uri|path|file|name|field|header|type|key_?id|length|len|prefix|endpoint|pattern)$", re.IGNORECASE)
TODO = re.compile(r"\b(TODO|FIXME|HACK|XXX)\b")
ENTRY_NAMES = {"main", "app", "index", "server", "cli", "manage", "wsgi", "asgi", "bot", "api", "routes", "router", "urls", "models", "views", "handlers", "service", "services"}


def language_of(path: str) -> str | None:
    return LANGUAGES.get(PurePosixPath(path).suffix.lower())


def is_test(path: str) -> bool:
    return bool(TEST_PATH.search(path))


def code_lines(text: str) -> int:
    return sum(1 for line in text.splitlines() if line.strip())


def _mask(value: str) -> str:
    v = value.strip("'\" ")
    return f"{v[:4]}…{v[-2:]} ({len(v)} симв.)" if len(v) > 8 else "…"


def find_secrets(snap: Snapshot) -> list[dict]:
    found = []
    for path, text in snap.files.items():
        lower = path.lower()
        if lower.endswith((".example", ".sample", ".md")) or "example" in lower or is_test(path):
            continue
        for i, line in enumerate(text.splitlines(), 1):
            if len(line) > 1000:
                continue
            for kind, rx in SECRET_PATTERNS:
                m = rx.search(line)
                if not m:
                    continue
                value = m.group(0)
                if kind == "пароль или секрет":
                    literal = re.search(r"['\"]([^'\"]{8,})['\"]\s*$", value) or re.search(r"[=:]\s*['\"]([^'\"]{8,})['\"]", value)
                    name = m.group(1) if m.groups() else ""
                    if (
                        not literal
                        or PLACEHOLDER.search(literal.group(1))
                        or NOT_SECRET_NAME.search(name)
                        or re.search(r"://|\{|\s", literal.group(1))
                    ):
                        continue
                    value = literal.group(1)
                found.append({"file": path, "line": i, "kind": kind, "masked": _mask(value)})
                break
        if len(found) >= 50:
            break
    return found


def find_injections(snap: Snapshot) -> list[dict]:
    out = []
    for path, text in snap.files.items():
        for i, line in enumerate(text.splitlines(), 1):
            if any(rx.search(line) for rx in INJECTION_PATTERNS):
                out.append({"file": path, "line": i, "text": line.strip()[:160]})
                if len(out) >= 20:
                    return out
    return out


def dependencies(snap: Snapshot) -> list[dict]:
    deps: dict[tuple[str, str], dict] = {}

    def add(eco: str, name: str, version: str | None, dev: bool = False):
        key = (eco, name.lower())
        if key not in deps:
            deps[key] = {"ecosystem": eco, "name": name, "version": version, "dev": dev}

    for path, text in snap.files.items():
        name = PurePosixPath(path).name
        if "/node_modules/" in f"/{path}":
            continue
        try:
            if name == "package.json":
                data = json.loads(text)
                for section, dev in (("dependencies", False), ("devDependencies", True)):
                    for n, v in (data.get(section) or {}).items():
                        add("npm", n, v if isinstance(v, str) else None, dev)
            elif re.fullmatch(r"requirements[\w.-]*\.txt", name):
                for line in text.splitlines():
                    line = line.split("#")[0].strip()
                    m = re.match(r"^([A-Za-z0-9_.\-\[\]]+)\s*(==|>=|~=|<=|>|<)?\s*([\w.*+-]+)?", line)
                    if m and not line.startswith("-"):
                        add("PyPI", re.sub(r"\[.*\]", "", m.group(1)), m.group(3) if m.group(2) == "==" else None, "dev" in name)
            elif name == "pyproject.toml":
                data = tomllib.loads(text)
                for spec in (data.get("project") or {}).get("dependencies", []) or []:
                    m = re.match(r"^([A-Za-z0-9_.\-]+)\s*(==)?\s*([\w.]+)?", spec)
                    if m:
                        add("PyPI", m.group(1), m.group(3) if m.group(2) else None)
                for n in ((data.get("tool") or {}).get("poetry") or {}).get("dependencies", {}) or {}:
                    if n.lower() != "python":
                        add("PyPI", n, None)
            elif name == "go.mod":
                for m in re.finditer(r"^\s*(?:require\s+)?([\w./-]+\.[\w./-]+)\s+(v[\w.+-]+)", text, re.MULTILINE):
                    add("Go", m.group(1), m.group(2))
        except (ValueError, tomllib.TOMLDecodeError):
            continue

    # Exact npm versions from package-lock (v2/v3).
    for path, text in snap.lockfiles.items():
        if PurePosixPath(path).name != "package-lock.json":
            continue
        try:
            packages = json.loads(text).get("packages") or {}
        except ValueError:
            continue
        for (eco, lname), d in deps.items():
            if eco == "npm":
                v = (packages.get(f"node_modules/{d['name']}") or {}).get("version")
                if v:
                    d["version"] = v
    for d in deps.values():
        if d["version"]:
            d["version"] = d["version"].lstrip("^~=v ") if d["ecosystem"] != "Go" else d["version"]
            if not re.match(r"^v?\d", d["version"]):
                d["version"] = None
    return list(deps.values())


async def vulnerabilities(deps: list[dict]) -> list[dict] | None:
    """Known CVEs for exact versions via the free OSV API. None = the lookup failed."""
    exact = [d for d in deps if d["version"]][:300]
    if not exact:
        return []
    queries = [{"package": {"name": d["name"], "ecosystem": d["ecosystem"]}, "version": d["version"]} for d in exact]
    try:
        async with httpx.AsyncClient(timeout=30) as c:
            r = await c.post("https://api.osv.dev/v1/querybatch", json={"queries": queries})
            r.raise_for_status()
            results = r.json().get("results", [])
            out = []
            for d, res in zip(exact, results):
                vulns = res.get("vulns") or []
                if vulns:
                    out.append({
                        "package": d["name"],
                        "version": d["version"],
                        "ecosystem": d["ecosystem"],
                        "ids": [v["id"] for v in vulns][:8],
                        "count": len(vulns),
                    })
            return out
    except (httpx.HTTPError, ValueError, KeyError):
        return None


def complexity(snap: Snapshot) -> dict:
    functions = []
    budget = 3_000_000
    for path, text in snap.files.items():
        lang = language_of(path)
        if not lang or lang in MARKUP or is_test(path) or len(text) > 200_000:
            continue
        budget -= len(text)
        if budget < 0:
            break
        try:
            info = lizard.analyze_file.analyze_source_code(path, text)
        except Exception:  # lizard can trip on unusual syntax; skip the file
            continue
        for f in info.function_list:
            functions.append({"file": path, "function": f.name, "line": f.start_line, "complexity": f.cyclomatic_complexity, "length": f.nloc})
    if not functions:
        return {"functions": 0, "avgComplexity": 0, "complexShare": 0, "longShare": 0, "hotspots": []}
    complex_ = [f for f in functions if f["complexity"] > 15]
    long_ = [f for f in functions if f["length"] > 80]
    hot = sorted(functions, key=lambda f: (-f["complexity"], -f["length"]))[:8]
    return {
        "functions": len(functions),
        "avgComplexity": round(sum(f["complexity"] for f in functions) / len(functions), 1),
        "complexShare": round(len(complex_) / len(functions), 3),
        "longShare": round(len(long_) / len(functions), 3),
        "hotspots": hot,
    }


def duplication(sources: dict[str, str]) -> float:
    windows = Counter()
    total = 0
    for text in sources.values():
        lines = [re.sub(r"\s+", "", l) for l in text.splitlines()]
        lines = [l for l in lines if len(l) > 3 and l not in ("}", "});", "end", "pass", "return")]
        for i in range(len(lines) - 5):
            windows[hashlib.md5("\n".join(lines[i:i + 6]).encode()).digest()] += 1
            total += 1
    if not total:
        return 0.0
    dup = sum(c for c in windows.values() if c > 1)
    return round(dup / total, 3)


def key_files(snap: Snapshot, hotspot_files: set[str], budget_chars: int) -> list[str]:
    """Files worth showing to the architecture model first: entry points, core modules, hotspots."""

    def rank(path: str) -> float:
        p = PurePosixPath(path)
        lang = language_of(path)
        size = len(snap.files[path])
        score = 0.0
        if lang and lang not in MARKUP:
            score += 10
        if p.stem.lower() in ENTRY_NAMES:
            score += 8
        if path in hotspot_files:
            score += 5
        if is_test(path):
            score -= 6
        score -= len(p.parts) * 0.8
        if size < 200:
            score -= 5
        if size > 60_000:
            score -= 4
        return score

    chosen, used = [], 0
    candidates = [p for p in snap.files if language_of(p) or PurePosixPath(p).name.lower().startswith(("readme", "dockerfile", "docker-compose", "package.json", "pyproject"))]
    for path in sorted(candidates, key=rank, reverse=True):
        size = len(snap.files[path])
        if used + size > budget_chars:
            continue
        chosen.append(path)
        used += size
    return chosen


def collect(snap: Snapshot) -> dict:
    lang_lines: dict[str, int] = defaultdict(int)
    src_lines = test_lines = 0
    sources: dict[str, str] = {}
    todo = 0
    for path, text in snap.files.items():
        lang = language_of(path)
        if not lang:
            continue
        n = code_lines(text)
        lang_lines[lang] += n
        if is_test(path):
            test_lines += n
        elif lang not in MARKUP:
            src_lines += n
            sources[path] = text
        todo += len(TODO.findall(text))
    total = sum(lang_lines.values()) or 1
    languages = sorted(
        ({"name": k, "lines": v, "percent": round(100 * v / total, 1)} for k, v in lang_lines.items()),
        key=lambda x: -x["lines"],
    )
    names = {PurePosixPath(p).name.lower(): p for p in snap.files}
    paths_lower = [p.lower() for p in snap.files]
    readme = next((snap.files[p] for p in snap.files if PurePosixPath(p).name.lower().startswith("readme") and "/" not in p), "")
    deps = dependencies(snap)
    frameworks = sorted({FRAMEWORKS[d["name"].lower()] for d in deps if d["name"].lower() in FRAMEWORKS})

    return {
        "files": len(snap.files),
        "skippedFiles": snap.skipped,
        "linesOfCode": sum(lang_lines.values()),
        "sourceLines": src_lines,
        "testLines": test_lines,
        "testRatio": round(test_lines / src_lines, 3) if src_lines else 0.0,
        "languages": languages,
        "dependencies": deps,
        "frameworks": frameworks,
        "ci": any(p.startswith(".github/workflows/") or p in (".gitlab-ci.yml", "jenkinsfile", ".circleci/config.yml") for p in paths_lower),
        "docker": any(n.startswith(("dockerfile", "docker-compose", "compose.y")) for n in names),
        "readmeChars": len(readme),
        "readmeSections": len(re.findall(r"^#{1,3} ", readme, re.MULTILINE)),
        "license": any(n.startswith(("license", "licence", "copying")) for n in names) or bool(snap.meta.get("license")),
        "envExample": any(n in (".env.example", ".env.sample", "example.env") for n in names),
        "lintConfig": any(n.startswith((".eslintrc", "eslint.config", ".prettierrc", "ruff.toml", ".flake8", ".golangci", ".editorconfig", "biome.json", ".pre-commit-config")) for n in names)
        or "[tool.ruff" in snap.files.get(names.get("pyproject.toml", ""), ""),
        "typeConfig": "tsconfig.json" in names or "mypy.ini" in names or "[tool.mypy" in snap.files.get(names.get("pyproject.toml", ""), ""),
        "todoCount": todo,
        "duplication": duplication(sources),
        "complexity": complexity(snap),
        "secrets": find_secrets(snap),
        "injections": find_injections(snap),
    }
