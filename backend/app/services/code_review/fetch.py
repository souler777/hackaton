"""Get a project's source as text, never executing it.

GitHub: repo metadata + contributors from the REST API, code from the commit tarball.
ZIP: uploaded archive. Archives are read in memory member by member (no extraction to disk):
symlinks, absolute / '..' paths, binaries, vendored and generated files are skipped; sizes are capped.
"""

from __future__ import annotations

import io
import re
import tarfile
import zipfile
from dataclasses import dataclass, field
from pathlib import PurePosixPath

import httpx

from app.core.config import get_settings


class FetchError(Exception):
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.message = message


@dataclass
class Snapshot:
    files: dict[str, str] = field(default_factory=dict)  # path -> text
    lockfiles: dict[str, str] = field(default_factory=dict)  # kept only for dependency versions
    skipped: int = 0
    total_bytes: int = 0
    name: str = ""
    url: str | None = None
    commit: str | None = None
    meta: dict = field(default_factory=dict)  # GitHub facts: stars, fork, createdAt, pushedAt, contributors...


SKIP_DIRS = {
    "node_modules", "vendor", "dist", "build", "out", ".next", ".nuxt", ".output", ".git", ".svn", ".hg",
    "__pycache__", ".venv", "venv", "env", ".tox", ".mypy_cache", ".pytest_cache", "coverage", "target",
    "bin", "obj", ".idea", ".vscode", ".gradle", "Pods", "DerivedData", "bower_components", ".terraform",
    "site-packages", "migrations_generated",
}
LOCKFILES = {"package-lock.json", "yarn.lock", "pnpm-lock.yaml", "poetry.lock", "Pipfile.lock", "Cargo.lock", "go.sum", "composer.lock"}
TEXT_EXTRA = {
    ".json", ".yml", ".yaml", ".toml", ".ini", ".cfg", ".md", ".txt", ".xml", ".gradle", ".env.example", ".properties",
}
SPECIAL_NAMES = {"dockerfile", "makefile", "procfile", "jenkinsfile", "gemfile", "license", "readme", ".gitignore", ".env.example"}
MINIFIED = re.compile(r"\.min\.(js|css)$|\.bundle\.js$|\.map$", re.IGNORECASE)


def _wanted(path: str) -> bool:
    parts = PurePosixPath(path).parts
    # Skip vendored / build dirs and hidden dirs (CI config dirs are kept).
    if any(p in SKIP_DIRS or (p.startswith(".") and p not in (".github", ".gitlab", ".circleci")) for p in parts[:-1]):
        return False
    name = parts[-1].lower()
    if MINIFIED.search(name):
        return False
    from app.services.code_review.dictionaries import LANGUAGES

    suffix = PurePosixPath(name).suffix
    return (
        suffix in LANGUAGES
        or suffix in TEXT_EXTRA
        or name in SPECIAL_NAMES
        or name.startswith(("readme", "license", "dockerfile", "docker-compose"))
        or name in {n.lower() for n in LOCKFILES}
        or name.startswith(".eslintrc") or name.startswith(".prettierrc")
    )


def _safe_path(raw: str) -> str | None:
    p = raw.replace("\\", "/")
    if p.startswith("/") or re.match(r"^[A-Za-z]:", p):
        return None
    parts = [x for x in PurePosixPath(p).parts if x not in ("", ".")]
    if any(x == ".." for x in parts):
        return None
    return "/".join(parts)


def _strip_root(paths: list[str]) -> str:
    """GitHub tarballs and many ZIPs wrap everything in one top folder; drop it."""
    tops = {p.split("/", 1)[0] for p in paths if "/" in p}
    if len(tops) == 1 and all("/" in p for p in paths):
        return tops.pop() + "/"
    return ""


def _decode(data: bytes) -> str | None:
    if b"\x00" in data[:8000]:
        return None  # binary
    for enc in ("utf-8", "cp1251"):
        try:
            return data.decode(enc)
        except UnicodeDecodeError:
            continue
    return None


def _add(snap: Snapshot, path: str, data: bytes) -> None:
    name = PurePosixPath(path).name
    text = _decode(data)
    if text is None:
        snap.skipped += 1
        return
    if name in LOCKFILES:
        snap.lockfiles[path] = text
        return
    # Generated / minified one-liners: very long lines are not hand-written code.
    if len(text) > 5000 and max((len(line) for line in text.splitlines()), default=0) > 2000:
        snap.skipped += 1
        return
    snap.files[path] = text
    snap.total_bytes += len(data)


def _limits():
    s = get_settings()
    return s.CODE_REVIEW_MAX_FILES, s.CODE_REVIEW_MAX_FILE_KB * 1024, s.CODE_REVIEW_MAX_ARCHIVE_MB * 1024 * 1024


def read_zip(data: bytes, name: str = "project") -> Snapshot:
    max_files, max_file, max_total = _limits()
    if len(data) > max_total:
        raise FetchError("archive_too_large", "Архив больше допустимого размера.")
    try:
        zf = zipfile.ZipFile(io.BytesIO(data))
    except zipfile.BadZipFile:
        raise FetchError("bad_archive", "Это не ZIP-архив.")
    snap = Snapshot(name=name)
    infos = []
    for info in zf.infolist():
        if info.is_dir() or (info.external_attr >> 16) & 0o170000 == 0o120000:  # dirs, symlinks
            continue
        safe = _safe_path(info.filename)
        if safe is None:  # absolute or '..' paths
            snap.skipped += 1
            continue
        infos.append((info, safe))
    root = _strip_root([safe for _, safe in infos])
    unpacked = 0
    for info, safe in infos:
        path = safe[len(root):] if root else safe
        if not path or not _wanted(path):
            snap.skipped += 1
            continue
        if info.file_size > max_file or (info.compress_size and info.file_size / info.compress_size > 200):
            snap.skipped += 1  # too big or a zip bomb
            continue
        unpacked += info.file_size
        if unpacked > max_total * 4 or len(snap.files) >= max_files:
            break
        _add(snap, path, zf.read(info))
    if not snap.files:
        raise FetchError("no_source", "В архиве не найден исходный код.")
    return snap


def read_tar(data: bytes, name: str) -> Snapshot:
    max_files, max_file, max_total = _limits()
    snap = Snapshot(name=name)
    try:
        tf = tarfile.open(fileobj=io.BytesIO(data), mode="r:gz")
    except tarfile.TarError:
        raise FetchError("bad_archive", "Не удалось прочитать архив репозитория.")
    members = [(m, _safe_path(m.name)) for m in tf.getmembers() if m.isfile()]  # symlinks / devices are not files
    snap.skipped += sum(1 for _, safe in members if safe is None)
    members = [(m, safe) for m, safe in members if safe is not None]
    root = _strip_root([safe for _, safe in members])
    unpacked = 0
    for m, safe in members:
        path = safe[len(root):] if root else safe
        if not path or not _wanted(path) or m.size > max_file:
            snap.skipped += 1
            continue
        unpacked += m.size
        if unpacked > max_total * 4 or len(snap.files) >= max_files:
            break
        f = tf.extractfile(m)
        if f:
            _add(snap, path, f.read())
    if not snap.files:
        raise FetchError("no_source", "В репозитории не найден исходный код.")
    return snap


GITHUB_URL = re.compile(r"^https?://(?:www\.)?github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+?)(?:\.git)?(?:/tree/([^?#]+))?/?(?:[?#].*)?$")


def parse_github(url: str) -> tuple[str, str, str | None]:
    m = GITHUB_URL.match(url.strip())
    if not m:
        raise FetchError("bad_github_url", "Нужна ссылка вида https://github.com/владелец/репозиторий.")
    return m.group(1), m.group(2), m.group(3)


async def fetch_github(url: str) -> Snapshot:
    s = get_settings()
    owner, repo, ref = parse_github(url)
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "splav-code-review"}
    if s.GITHUB_TOKEN:
        headers["Authorization"] = f"Bearer {s.GITHUB_TOKEN}"
    async with httpx.AsyncClient(timeout=60, headers=headers, follow_redirects=True) as gh:
        r = await gh.get(f"https://api.github.com/repos/{owner}/{repo}")
        if r.status_code == 404:
            raise FetchError("repo_not_found", "Репозиторий не найден или закрыт.")
        if r.status_code == 403:
            raise FetchError("github_rate_limited", "GitHub временно ограничил запросы. Попробуйте позже.")
        r.raise_for_status()
        info = r.json()
        if info.get("size", 0) > s.CODE_REVIEW_MAX_ARCHIVE_MB * 1024 * 3:
            raise FetchError("archive_too_large", "Репозиторий слишком большой для проверки.")
        ref = ref or info.get("default_branch") or "main"
        c = await gh.get(f"https://api.github.com/repos/{owner}/{repo}/commits/{ref}")
        if c.status_code != 200:
            raise FetchError("ref_not_found", "Ветка или коммит не найдены.")
        commit = c.json()
        sha = commit["sha"]
        contributors = []
        cr = await gh.get(f"https://api.github.com/repos/{owner}/{repo}/contributors", params={"per_page": 100})
        if cr.status_code == 200 and isinstance(cr.json(), list):
            contributors = [{"login": x.get("login"), "commits": x.get("contributions", 0)} for x in cr.json()]
        tar = await gh.get(f"https://api.github.com/repos/{owner}/{repo}/tarball/{sha}")
        if tar.status_code != 200:
            raise FetchError("download_failed", "Не удалось скачать код репозитория.")
        if len(tar.content) > s.CODE_REVIEW_MAX_ARCHIVE_MB * 1024 * 1024:
            raise FetchError("archive_too_large", "Репозиторий слишком большой для проверки.")

    snap = read_tar(tar.content, f"{owner}/{repo}")
    snap.url = f"https://github.com/{owner}/{repo}"
    snap.commit = sha
    snap.meta = {
        "owner": owner,
        "fork": bool(info.get("fork")),
        "stars": info.get("stargazers_count", 0),
        "createdAt": info.get("created_at"),
        "pushedAt": info.get("pushed_at"),
        "license": (info.get("license") or {}).get("spdx_id"),
        "description": info.get("description"),
        "lastCommitAt": ((commit.get("commit") or {}).get("committer") or {}).get("date"),
        "contributors": contributors,
    }
    return snap
