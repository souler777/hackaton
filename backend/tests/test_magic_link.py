"""Magic link registration: email → letter with a link → account → choose account type."""

from urllib.parse import parse_qs, urlparse

from app.core import clock
from app.services import mailer


def _token(resp) -> str:
    return parse_qs(urlparse(resp.json()["devLink"]).query)["token"][0]


def test_register_by_link_then_choose_account_type(api):
    r = api.post("/auth/magic-link", json={"email": "New@Example.com", "displayName": "Новичок"})
    assert r.status_code == 202, r.text
    body = r.json()
    assert body["sent"] is True and body["expiresInMinutes"] == 15
    assert body["devLink"].startswith("http://localhost:3000/auth/magic?token=")

    auth = api.post("/auth/magic-link/verify", json={"token": _token(r)})
    assert auth.status_code == 200, auth.text
    user = auth.json()["user"]
    assert user["email"] == "new@example.com" and user["displayName"] == "Новичок"
    assert user["role"] is None and user["workFormat"] is None  # → account type screen
    token = auth.json()["accessToken"]

    # Account type alone, work format on the next screen.
    chosen = api.patch("/auth/me/onboarding", token, json={"role": "developer"}).json()
    assert chosen["role"] == "developer" and chosen["workFormat"] is None
    assert api.get("/developers/me", token).status_code == 200
    done = api.patch("/auth/me/onboarding", token, json={"role": "developer", "workFormat": "solo"}).json()
    assert done["workFormat"] == "solo" and done["companyVerified"] is False


def test_link_is_one_time(api):
    r = api.post("/auth/magic-link", json={"email": "once@example.com"})
    t = _token(r)
    assert api.post("/auth/magic-link/verify", json={"token": t}).status_code == 200
    again = api.post("/auth/magic-link/verify", json={"token": t})
    assert again.status_code == 400 and again.json()["code"] == "magic_link_used"


def test_link_expires(api):
    r = api.post("/auth/magic-link", json={"email": "late@example.com"})
    clock.shift(minutes=16)
    late = api.post("/auth/magic-link/verify", json={"token": _token(r)})
    assert late.status_code == 400 and late.json()["code"] == "magic_link_expired"


def test_new_link_replaces_old(api):
    old = _token(api.post("/auth/magic-link", json={"email": "two@example.com"}))
    new = _token(api.post("/auth/magic-link", json={"email": "two@example.com"}))
    assert api.post("/auth/magic-link/verify", json={"token": old}).json()["code"] == "magic_link_invalid"
    assert api.post("/auth/magic-link/verify", json={"token": new}).status_code == 200
    assert api.post("/auth/magic-link/verify", json={"token": "x" * 43}).json()["code"] == "magic_link_invalid"


def test_existing_account_signs_in_and_keeps_role(api):
    token = api.user("known@example.com", "entrepreneur")
    me = api.get("/auth/me", token).json()
    r = api.post("/auth/magic-link", json={"email": "known@example.com"})
    user = api.post("/auth/magic-link/verify", json={"token": _token(r)}).json()["user"]
    assert user["id"] == me["id"] and user["role"] == "entrepreneur"


def test_rate_limit(api):
    for _ in range(5):
        assert api.post("/auth/magic-link", json={"email": "spam@example.com"}).status_code == 202
    r = api.post("/auth/magic-link", json={"email": "spam@example.com"})
    assert r.status_code == 429 and r.json()["code"] == "too_many_requests"
    clock.shift(hours=1, minutes=1)
    assert api.post("/auth/magic-link", json={"email": "spam@example.com"}).status_code == 202


def test_passwordless_account_cannot_use_password_login(api):
    r = api.post("/auth/magic-link", json={"email": "nopass@example.com"})
    api.post("/auth/magic-link/verify", json={"token": _token(r)})
    bad = api.post("/auth/login", json={"email": "nopass@example.com", "password": "anything"})
    assert bad.status_code == 401 and bad.json()["code"] == "invalid_credentials"


def test_with_smtp_letter_is_sent_and_link_hidden(api, monkeypatch):
    sent = {}

    async def fake_send(to, subject, text, html=None):
        sent.update(to=to, subject=subject, text=text, html=html)

    monkeypatch.setattr(mailer, "configured", lambda: True)
    monkeypatch.setattr(mailer, "send", fake_send)
    r = api.post("/auth/magic-link", json={"email": "mail@example.com"})
    assert r.status_code == 202 and r.json().get("devLink") is None
    assert sent["to"] == "mail@example.com" and "auth/magic?token=" in sent["text"] and "Продолжить" in sent["html"]
    # The bare code is in the letter too, so the flow can be finished in Swagger.
    token = sent["text"].split("auth/magic?token=")[1].split()[0]
    assert f"Код подтверждения: {token}" in sent["text"] and token in sent["html"]
    assert api.post("/auth/magic-link/verify", json={"token": token}).status_code == 200


def test_smtp_failure_is_reported(api, monkeypatch):
    async def broken(*a, **k):
        raise mailer.MailError("down")

    monkeypatch.setattr(mailer, "configured", lambda: True)
    monkeypatch.setattr(mailer, "send", broken)
    r = api.post("/auth/magic-link", json={"email": "fail@example.com"})
    assert r.status_code == 502 and r.json()["code"] == "email_send_failed"
