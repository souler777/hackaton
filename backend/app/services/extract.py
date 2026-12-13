"""Plain text out of uploaded documents, for the AI to read. Unknown formats give an empty string."""

from __future__ import annotations

import io
import re
import zipfile

TEXT_EXT = (
    ".txt", ".md", ".csv", ".tsv", ".json", ".yaml", ".yml", ".xml", ".html", ".htm", ".log", ".ini", ".toml",
    ".py", ".js", ".ts", ".vue", ".java", ".kt", ".go", ".rs", ".cs", ".php", ".rb", ".sql", ".sh", ".swift", ".cpp", ".c", ".h",
)
MAX_CHARS = 60_000


def _decode(data: bytes) -> str:
    for enc in ("utf-8", "cp1251"):
        try:
            return data.decode(enc)
        except UnicodeDecodeError:
            continue
    return data.decode("utf-8", "replace")


def _docx(data: bytes) -> str:
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            xml = z.read("word/document.xml").decode("utf-8", "replace")
    except (zipfile.BadZipFile, KeyError):
        return ""
    xml = re.sub(r"</w:p>", "\n", xml)
    return re.sub(r"<[^>]+>", "", xml)


def _xlsx(data: bytes) -> str:
    """Shared strings of the workbook — enough for the AI to see what the table is about."""
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            xml = z.read("xl/sharedStrings.xml").decode("utf-8", "replace")
    except (zipfile.BadZipFile, KeyError):
        return ""
    return "\n".join(re.findall(r"<t[^>]*>([^<]*)</t>", xml))


def _pdf(data: bytes) -> str:
    try:
        from pypdf import PdfReader
    except ImportError:
        return ""
    try:
        reader = PdfReader(io.BytesIO(data))
        return "\n".join((page.extract_text() or "") for page in reader.pages[:40])
    except Exception:
        return ""


def text_of(name: str, data: bytes) -> str:
    lower = name.lower()
    if lower.endswith(".docx"):
        out = _docx(data)
    elif lower.endswith(".xlsx"):
        out = _xlsx(data)
    elif lower.endswith(".pdf"):
        out = _pdf(data)
    elif lower.endswith(TEXT_EXT):
        out = _decode(data)
    else:
        out = ""
    return out[:MAX_CHARS]


def is_code_archive(name: str, data: bytes) -> bool:
    return name.lower().endswith(".zip") and data.startswith(b"PK")
