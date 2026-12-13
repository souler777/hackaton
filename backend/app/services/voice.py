"""Speech to text through Whisper on Infron (OpenAI-compatible /audio/transcriptions). Audio is not stored."""

from __future__ import annotations

import logging
from collections import deque
from datetime import timedelta

import httpx
from fastapi import UploadFile

from app.core import clock
from app.core.config import get_settings
from app.core.errors import ApiError

log = logging.getLogger("app.voice")
_calls: dict[str, deque] = {}


def _rate(user_id: str) -> None:
    limit = get_settings().TRANSCRIBE_PER_HOUR
    q = _calls.setdefault(user_id, deque())
    edge = clock.now() - timedelta(hours=1)
    while q and q[0] < edge:
        q.popleft()
    if len(q) >= limit:
        raise ApiError(429, "too_many_requests", "Слишком много голосовых запросов. Попробуйте через час.")
    q.append(clock.now())


async def transcribe(user_id: str, audio: UploadFile) -> str:
    s = get_settings()
    if not s.INFRON_API_KEY:
        raise ApiError(503, "transcribe_unavailable", "Голосовой ввод не настроен на сервере.")
    limit = s.TRANSCRIBE_MAX_MB * 1024 * 1024
    data = await audio.read(limit + 1)
    if len(data) > limit:
        raise ApiError(413, "audio_too_large", f"Запись больше {s.TRANSCRIBE_MAX_MB} МБ — говорите короче.")
    if len(data) < 1000:
        raise ApiError(400, "audio_too_short", "Запись слишком короткая.")
    _rate(user_id)
    name = audio.filename or "voice.webm"
    try:
        async with httpx.AsyncClient(base_url=s.INFRON_BASE_URL, timeout=60) as client:
            r = await client.post(
                "/audio/transcriptions",
                headers={"Authorization": f"Bearer {s.INFRON_API_KEY}", "User-Agent": "curl/8.9.1"},
                data={"model": s.WHISPER_MODEL, "language": "ru"},
                files={"file": (name, data, audio.content_type or "audio/webm")},
            )
            r.raise_for_status()
            text = str(r.json().get("text") or "").strip()
    except Exception as e:
        log.warning("transcribe failed: %s", e)
        raise ApiError(502, "transcribe_failed", "Не удалось распознать речь. Попробуйте ещё раз.")
    if not text:
        raise ApiError(422, "nothing_heard", "Речь не распознана — говорите ближе к микрофону.")
    return text
