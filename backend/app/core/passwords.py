"""Password policy and a login brute-force guard.

Policy: at least 8 characters, letters and digits, not a well-known password.
Guard: after LOGIN_MAX_FAILURES wrong passwords for one email (or LOGIN_MAX_FAILURES_IP from one address)
within LOGIN_WINDOW, sign-in is refused with 429 until the window passes. In-process state: the server runs
one uvicorn worker, so this is enough for the prototype; a restart clears it.
"""

from __future__ import annotations

import re
from collections import deque
from datetime import datetime, timedelta

from app.core import clock

COMMON = {
    "12345678", "123456789", "1234567890", "password", "password1", "qwerty123", "qwertyuiop", "11111111",
    "00000000", "iloveyou", "admin123", "qwerty12", "1q2w3e4r", "1q2w3e4r5t", "zaq12wsx", "abc12345",
    "password123", "123qweasd", "qwe123qwe", "йцукенгш", "пароль123",
}

LOGIN_WINDOW = timedelta(minutes=15)
LOGIN_MAX_FAILURES = 5
LOGIN_MAX_FAILURES_IP = 30


def check_password(password: str) -> str | None:
    """Return a Russian explanation of what is wrong, or None when the password is acceptable."""
    if len(password) < 8:
        return "Пароль должен быть не короче 8 символов."
    if not re.search(r"[A-Za-zА-Яа-яЁё]", password) or not re.search(r"\d", password):
        return "Пароль должен содержать буквы и цифры."
    if password.lower() in COMMON or len(set(password)) < 4:
        return "Слишком простой пароль — его легко подобрать."
    return None


class LoginGuard:
    def __init__(self) -> None:
        self._fails: dict[str, deque[datetime]] = {}

    def _recent(self, key: str) -> deque[datetime]:
        q = self._fails.setdefault(key, deque())
        edge = clock.now() - LOGIN_WINDOW
        while q and q[0] < edge:
            q.popleft()
        return q

    def retry_after(self, email: str, ip: str | None) -> int:
        """Seconds until the next attempt is allowed (0 = allowed now)."""
        waits = []
        for key, limit in ((f"e:{email}", LOGIN_MAX_FAILURES), (f"i:{ip}", LOGIN_MAX_FAILURES_IP)):
            if key == "i:None":
                continue
            q = self._recent(key)
            if len(q) >= limit:
                waits.append(int((q[0] + LOGIN_WINDOW - clock.now()).total_seconds()) + 1)
        return max(waits, default=0)

    def failed(self, email: str, ip: str | None) -> None:
        now = clock.now()
        self._recent(f"e:{email}").append(now)
        if ip:
            self._recent(f"i:{ip}").append(now)

    def succeeded(self, email: str) -> None:
        self._fails.pop(f"e:{email}", None)

    def reset(self) -> None:
        self._fails.clear()


login_guard = LoginGuard()
