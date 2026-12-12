"""Lifecycle rules: key TTL / AFK / revoke / 409, task publish / freeze / expiry / silence, proofs."""


from sqlalchemy import update

from app import models as m
from app.core import clock
from conftest import GOOD_TASK, start_pilot


def _grant(api, world):
    pilot = start_pilot(api, world, world["dev_a"], world["dev_a_id"])
    return api.post(f"/pilots/{pilot['id']}/confirm", world["ent"]).json()["key"]


def test_key_expires_after_14_days(api, world):
    key = _grant(api, world)
    clock.shift(days=13)
    api.post(f"/keys/{key['id']}/touch", world["dev_a"])
    assert api.get("/keys/me", world["dev_a"]).json()[0]["daysLeft"] == 1
    clock.shift(days=1, minutes=1)
    assert api.get("/keys/me", world["dev_a"]).json() == []
    history = api.get("/keys", world["dev_a"], params={"mine": "true"}).json()
    assert history[0]["revoked"] is True and history[0]["daysLeft"] == 0
    assert "key_revoked" in [n["type"] for n in api.get("/notifications", world["dev_a"]).json()]


def test_key_afk_warning_then_revoke(api, world):
    key = _grant(api, world)
    clock.shift(days=5, minutes=1)
    assert api.get("/keys/me", world["dev_a"]).json()[0]["id"] == key["id"]
    assert "key_afk_warning" in [n["type"] for n in api.get("/notifications", world["dev_a"]).json()]
    clock.shift(days=1)
    assert api.get("/keys/me", world["dev_a"]).json() == []
    # The pain is open again for everyone.
    assert api.get("/keys", world["dev_b"]).json() == []


def test_touch_resets_afk(api, world):
    key = _grant(api, world)
    clock.shift(days=4)
    touched = api.post(f"/keys/{key['id']}/touch", world["dev_a"]).json()
    assert touched["lastOrderTouchAt"]
    clock.shift(days=4)
    assert len(api.get("/keys/me", world["dev_a"]).json()) == 1
    assert api.post(f"/keys/{key['id']}/touch", world["dev_b"]).json()["code"] == "not_key_holder"


def test_manual_revoke_by_holder_only(api, world):
    key = _grant(api, world)
    assert api.post(f"/keys/{key['id']}/revoke", world["dev_b"]).status_code == 403
    revoked = api.post(f"/keys/{key['id']}/revoke", world["dev_a"]).json()
    assert revoked["revoked"] is True
    assert api.post(f"/keys/{key['id']}/touch", world["dev_a"]).json()["code"] == "key_inactive"


def test_confirm_conflicts_with_foreign_key(api, world, client):
    """Race: a pilot on a pain started before someone else got the key → confirm returns 409 and changes nothing."""
    ent2 = api.user("ent2@example.com", "entrepreneur")
    t2 = api.post("/tasks", ent2, json={**GOOD_TASK, "title": "Тот же разбор жалоб"}).json()
    t2 = api.post(f"/tasks/{t2['id']}/publish", ent2).json()
    assert t2["painId"] == world["task"]["painId"]
    pilot_b = start_pilot(api, {**world, "ent": ent2}, world["dev_b"], world["dev_b_id"], task_id=t2["id"])

    _grant(api, world)  # dev A gets the key on the same pain

    r = api.post(f"/pilots/{pilot_b['id']}/confirm", ent2)
    assert r.status_code == 409 and r.json()["code"] == "pain_locked"
    assert api.get(f"/pilots/{pilot_b['id']}", ent2).json()["status"] == "awaiting_confirm"


def test_failed_pilot_revokes_holders_key(api, world):
    key = _grant(api, world)
    ent2 = api.user("ent2@example.com", "entrepreneur")
    t2 = api.post("/tasks", ent2, json={**GOOD_TASK, "title": "Ещё разбор жалоб"}).json()
    api.post(f"/tasks/{t2['id']}/publish", ent2)
    pilot = start_pilot(api, {**world, "ent": ent2}, world["dev_a"], world["dev_a_id"], task_id=t2["id"])
    failed = api.post(f"/pilots/{pilot['id']}/fail", ent2).json()
    assert failed["status"] == "failed"
    assert api.get("/keys/me", world["dev_a"]).json() == []
    assert api.get(f"/tasks/{t2['id']}", ent2).json()["status"] == "matching"
    hist = api.get("/keys", world["dev_a"], params={"mine": "true"}).json()
    assert hist[0]["id"] == key["id"] and hist[0]["revoked"]


def test_same_holder_gets_no_second_key(api, world):
    _grant(api, world)
    ent2 = api.user("ent2@example.com", "entrepreneur")
    t2 = api.post("/tasks", ent2, json={**GOOD_TASK, "title": "Разбор жалоб, филиал"}).json()
    api.post(f"/tasks/{t2['id']}/publish", ent2)
    pilot = start_pilot(api, {**world, "ent": ent2}, world["dev_a"], world["dev_a_id"], task_id=t2["id"])
    body = api.post(f"/pilots/{pilot['id']}/confirm", ent2).json()
    assert body["key"] is None
    assert len(api.get("/keys/me", world["dev_a"]).json()) == 1


def test_publish_blocks_unrealistic_unless_forced(api):
    ent = api.user("e@example.com", "entrepreneur")
    t = api.post("/tasks", ent, json={"title": "Хотим ИИ", "pain": "всё плохо"}).json()
    review = api.post(f"/tasks/{t['id']}/ai-review", ent).json()
    assert review["unrealistic"] is True and "не задан измеримый результат" in review["aiFlags"] and review["hints"]

    r = api.post(f"/tasks/{t['id']}/publish", ent)
    assert r.status_code == 400 and r.json()["code"] == "task_unrealistic"
    assert api.get(f"/tasks/{t['id']}", ent).json()["status"] == "draft"

    forced = api.post(f"/tasks/{t['id']}/publish", ent, params={"force": "true"}).json()
    assert forced["status"] == "published" and forced["unrealistic"] is True
    assert api.post(f"/tasks/{t['id']}/publish", ent).json()["code"] == "task_not_draft"


def test_tasks_are_private(api):
    a = api.user("a@example.com", "entrepreneur")
    b = api.user("b@example.com", "entrepreneur")
    t = api.post("/tasks", a, json=GOOD_TASK).json()
    assert api.get(f"/tasks/{t['id']}", b).json()["code"] == "not_task_owner"
    assert api.get("/tasks", b).json() == []
    assert api.get("/tasks/nope", a).status_code == 404


def test_patch_counts_edits_and_auto_freezes(api):
    ent = api.user("e@example.com", "entrepreneur")
    t = api.post("/tasks", ent, json=GOOD_TASK).json()
    assert api.patch(f"/tasks/{t['id']}", ent, json={"kpi": "accuracy ≥ 85% на 50 кейсах"}).json()["editCount"] == 1
    api.post(f"/tasks/{t['id']}/publish", ent)
    for i in range(8):
        last = api.patch(f"/tasks/{t['id']}", ent, json={"constraints": f"правка {i}"}).json()
    assert last["status"] == "frozen" and last["frozen"] is True and last["frozenReason"]
    assert "task_frozen" in [n["type"] for n in api.get("/notifications", ent).json()]


def test_manual_freeze_pauses_timer(api):
    ent = api.user("e@example.com", "entrepreneur")
    t = api.post("/tasks", ent, json=GOOD_TASK).json()
    published = api.post(f"/tasks/{t['id']}/publish", ent).json()
    frozen = api.post(f"/tasks/{t['id']}/freeze", ent, json={"reason": "сузим задачу"}).json()
    assert frozen["status"] == "frozen" and frozen["frozenReason"] == "сузим задачу"
    clock.shift(days=30)  # longer than the TTL — frozen tasks do not expire
    back = api.post(f"/tasks/{t['id']}/unfreeze", ent).json()
    assert back["status"] == "published" and back["frozen"] is False
    from datetime import datetime

    left = datetime.fromisoformat(back["expiresAt"]) - clock.now()
    full = datetime.fromisoformat(published["expiresAt"]) - datetime.fromisoformat(published["publishedAt"])
    assert abs((left - full).total_seconds()) < 60
    assert api.post(f"/tasks/{t['id']}/unfreeze", ent).json()["code"] == "task_not_frozen"


def test_task_expires_and_warns(api):
    ent = api.user("e@example.com", "entrepreneur")
    t = api.post("/tasks", ent, json=GOOD_TASK).json()
    api.post(f"/tasks/{t['id']}/publish", ent)
    clock.shift(days=19)
    api.get("/tasks", ent)
    assert "task_expiring" in [n["type"] for n in api.get("/notifications", ent).json()]
    clock.shift(days=3)
    assert api.get(f"/tasks/{t['id']}", ent).json()["status"] == "expired"
    dev = api.user("d@example.com", "developer")
    assert all(o["taskId"] != t["id"] for o in api.get("/orders", dev).json())
    # An expired task can be refreshed and published again.
    assert api.post(f"/tasks/{t['id']}/publish", ent).json()["status"] == "published"


def test_silence_shortens_expiry(api, client):
    ent = api.user("e@example.com", "entrepreneur")
    t = api.post("/tasks", ent, json=GOOD_TASK).json()
    before = api.post(f"/tasks/{t['id']}/publish", ent).json()["expiresAt"]

    async def ask():
        async with client.app.state.sessionmaker() as s:
            await s.execute(update(m.Task).where(m.Task.id == t["id"]).values(last_question_at=clock.now()))
            await s.commit()

    client.portal.call(ask)
    clock.shift(hours=73)
    after = api.get(f"/tasks/{t['id']}", ent).json()
    assert after["expiresAt"] < before
    assert "silence_warning" in [n["type"] for n in api.get("/notifications", ent).json()]


def test_task_in_pilot_is_locked_for_edits(api, world):
    start_pilot(api, world, world["dev_a"], world["dev_a_id"])
    r = api.patch(f"/tasks/{world['task']['id']}", world["ent"], json={"kpi": "другое"})
    assert r.status_code == 409 and r.json()["code"] == "task_locked"


def test_proofs_and_expertise(api):
    dev = api.user("d@example.com", "developer", name="Дев")
    p1 = api.post("/developers/me/proofs", dev, json={"kind": "project", "title": "Прогноз спроса для сети магазинов", "note": "сезонность"}).json()
    api.post("/developers/me/proofs", dev, json={"kind": "repo", "title": "Чат-бот для поддержки", "url": "https://example.com/repo"})
    cats = api.post("/developers/me/expertise/recompute", dev).json()
    names = {c["name"]: c for c in cats}
    assert "Прогнозирование" in names and p1["id"] in names["Прогнозирование"]["evidenceIds"]
    assert names["Прогнозирование"]["verdict"] in ("weak", "partial", "expert")
    assert api.get("/developers/me/categories", dev).json() == cats

    assert api.delete(f"/developers/me/proofs/{p1['id']}", dev).status_code == 204
    assert all(p1["id"] not in c["evidenceIds"] for c in api.get("/developers/me/categories", dev).json())
    assert len(api.get("/developers/me/proofs", dev).json()) == 1
    assert api.delete("/developers/me/proofs/nope", dev).status_code == 404

    me = api.patch("/developers/me", dev, json={"name": "Новое имя", "company": "ООО Код"}).json()
    assert me["name"] == "Новое имя" and me["company"] == "ООО Код"
    assert api.get(f"/developers/{me['id']}").json()["name"] == "Новое имя"


def test_upload_txt_creates_draft(api):
    ent = api.user("e@example.com", "entrepreneur")
    content = "Название: Сверка накладных\nОтрасль: логистика\nБоль: бухгалтер сверяет 300 накладных в неделю\nKPI: время сверки −50% за месяц\n".encode()
    r = api.post("/tasks/upload", ent, files={"file": ("tz.txt", content, "text/plain")})
    assert r.status_code == 201, r.text
    t = r.json()
    assert t["status"] == "draft" and t["title"] == "Сверка накладных" and t["industry"] == "логистика"
    assert "300 накладных" in t["pain"] and t["kpi"].startswith("время сверки")

    pdf = api.post("/tasks/upload", ent, files={"file": ("tz.pdf", b"%PDF-1.4", "application/pdf")}).json()
    assert pdf["title"] == "ТЗ из файла: tz.pdf"


def test_notifications_read(api, world):
    start_pilot(api, world, world["dev_a"], world["dev_a_id"])
    items = api.get("/notifications", world["ent"]).json()
    nid = items[0]["id"]
    assert api.post(f"/notifications/{nid}/read", world["ent"]).status_code == 204
    assert next(n for n in api.get("/notifications", world["ent"]).json() if n["id"] == nid)["read"] is True
    assert api.post(f"/notifications/{nid}/read", world["dev_b"]).status_code == 404


def test_error_shape(api):
    r = api.post("/auth/register", json={"email": "bad", "password": "1"})
    assert r.status_code == 422 and r.json()["code"] == "validation_error" and isinstance(r.json()["detail"]["fields"], list)
