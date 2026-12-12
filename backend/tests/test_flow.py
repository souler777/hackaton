"""The demo criterion from docs/frontend-phases.md, end to end through the API:
entrepreneur creates a pain → sees developers → role-swap → pilot → confirm KPI →
developer gets a 14-day key → another developer sees the orders on that pain as locked."""

from conftest import GOOD_TASK, start_pilot


def test_auth_register_login_refresh_me(api):
    r = api.post("/auth/register", json={"email": "Me@Example.com", "password": "secret123", "displayName": "Я"})
    assert r.status_code == 201
    body = r.json()
    assert body["user"]["email"] == "me@example.com"
    assert body["user"]["role"] is None and body["user"]["companyVerified"] is False

    assert api.post("/auth/register", json={"email": "me@example.com", "password": "secret123", "displayName": "x"}).json()["code"] == "email_taken"
    assert api.post("/auth/login", json={"email": "me@example.com", "password": "wrong"}).status_code == 401

    login = api.post("/auth/login", json={"email": "me@example.com", "password": "secret123"}).json()
    assert api.get("/auth/me", login["accessToken"]).json()["displayName"] == "Я"

    refreshed = api.post("/auth/refresh", json={"refreshToken": login["refreshToken"]})
    assert refreshed.status_code == 200 and refreshed.json()["accessToken"]
    # An access token is not a refresh token.
    assert api.post("/auth/refresh", json={"refreshToken": login["accessToken"]}).status_code == 401
    assert api.get("/auth/me").json()["code"] == "not_authenticated"
    assert api.get("/auth/me", "garbage").json()["code"] == "invalid_token"


def test_onboarding_company_and_role_lock(api):
    token = api.post("/auth/register", json={"email": "c@example.com", "password": "secret123", "displayName": "C"}).json()["accessToken"]
    u = api.patch("/auth/me/onboarding", token, json={"role": "entrepreneur", "workFormat": "company", "companyVerified": True}).json()
    assert u["role"] == "entrepreneur" and u["companyVerified"] is True
    solo = api.patch("/auth/me/onboarding", token, json={"role": "entrepreneur", "workFormat": "solo", "companyVerified": True}).json()
    assert solo["companyVerified"] is False
    r = api.patch("/auth/me/onboarding", token, json={"role": "developer", "workFormat": "solo"})
    assert r.status_code == 409 and r.json()["code"] == "role_locked"


def test_roles_are_enforced(api):
    ent = api.user("e@example.com", "entrepreneur")
    dev = api.user("d@example.com", "developer")
    assert api.get("/orders", ent).json()["code"] == "role_required"
    assert api.post("/tasks", dev, json=GOOD_TASK).status_code == 403
    assert api.get("/developers/me", ent).status_code == 403


def test_happy_path_key_and_lock(api, world):
    ent, dev_a, dev_b = world["ent"], world["dev_a"], world["dev_b"]
    task = world["task"]
    assert task["status"] == "published" and task["painId"] and task["expiresAt"]

    matches = api.get(f"/tasks/{task['id']}/matches", ent).json()
    assert matches[0]["developerId"] == world["dev_a_id"]
    assert matches[0]["matchPercent"] > 0 and matches[0]["rationale"]
    assert api.get(f"/tasks/{task['id']}", ent).json()["status"] == "matching"

    # Both developers see the order as open before the pilot.
    for token in (dev_a, dev_b):
        card = next(o for o in api.get("/orders", token).json() if o["taskId"] == task["id"])
        assert card["access"] == "open"
        assert card["budget"] == "120 000 ₽" and card["deadline"] == "2 недели"

    pilot = start_pilot(api, world, dev_a, world["dev_a_id"])
    assert pilot["status"] == "awaiting_confirm"
    assert api.get(f"/tasks/{task['id']}", ent).json()["status"] == "in_pilot"
    types = [n["type"] for n in api.get("/notifications", ent).json()]
    assert "pilot_awaiting_confirm" in types

    confirmed = api.post(f"/pilots/{pilot['id']}/confirm", ent)
    assert confirmed.status_code == 200, confirmed.text
    body = confirmed.json()
    assert body["pilot"]["status"] == "confirmed"
    key = body["key"]
    assert key["holderDeveloperId"] == world["dev_a_id"]
    assert key["daysLeft"] == 14 and key["painId"] == task["painId"]
    assert api.get(f"/tasks/{task['id']}", ent).json()["status"] == "done"

    assert [k["id"] for k in api.get("/keys/me", dev_a).json()] == [key["id"]]
    assert key["id"] in api.get(f"/developers/{world['dev_a_id']}").json()["activeKeyIds"]
    found = api.get("/keys/by-pain", dev_b, params={"painId": task["painId"], "industry": "Ритейл"}).json()
    assert found["id"] == key["id"]

    # A similar order from another business falls under the same key.
    ent2 = api.user("ent2@example.com", "entrepreneur")
    similar = api.post("/tasks", ent2, json={**GOOD_TASK, "title": "Разбор жалоб: второй магазин", "pain": "Операторы тратят 4 часа в день на ручной разбор жалоб покупателей"}).json()
    published = api.post(f"/tasks/{similar['id']}/publish", ent2).json()
    assert published["painId"] == task["painId"]

    card_a = next(o for o in api.get("/orders", dev_a).json() if o["taskId"] == similar["id"])
    card_b = next(o for o in api.get("/orders", dev_b).json() if o["taskId"] == similar["id"])
    assert card_a["access"] == "exclusive-you"
    assert card_b["access"] == "locked-by-other" and card_b["keyHolderId"] == world["dev_a_id"]

    # Only the holder is offered for the locked pain; others cannot be invited.
    only = api.get(f"/tasks/{similar['id']}/matches", ent2).json()
    assert [m["developerId"] for m in only] == [world["dev_a_id"]]
    r = api.post("/role-swaps", ent2, json={"taskId": similar["id"], "developerId": world["dev_b_id"]})
    assert r.status_code == 409 and r.json()["code"] == "pain_locked"


def test_pilot_starts_without_role_swap(api, world):
    ent, task = world["ent"], world["task"]
    r = api.post("/pilots", ent, json={"taskId": task["id"], "developerId": "dev-nope"})
    assert r.status_code == 404 and r.json()["code"] == "developer_not_found"
    r = api.post("/pilots", ent, json={"taskId": task["id"], "developerId": world["dev_a_id"]})
    assert r.status_code == 201 and r.json()["status"] == "active"


def test_legacy_role_swap_still_judges_answers(api, world):
    ent, task = world["ent"], world["task"]
    swap = api.post("/role-swaps", ent, json={"taskId": task["id"], "developerId": world["dev_a_id"]}).json()
    # Lazy answers fail the swap.
    api.post(f"/role-swaps/{swap['id']}/submit", ent, json={"asRole": "entrepreneur_as_developer", "answers": ["ок", "да"]})
    failed = api.post(f"/role-swaps/{swap['id']}/submit", world["dev_a"], json={"asRole": "developer_as_entrepreneur", "answers": ["норм"]}).json()
    assert failed["status"] == "failed"
    assert api.post(f"/role-swaps/{swap['id']}/submit", ent, json={"asRole": "entrepreneur_as_developer", "answers": ["x"]}).json()["code"] == "role_swap_closed"


def test_role_swap_sides_and_visibility(api, world):
    ent, task = world["ent"], world["task"]
    swap = api.post("/role-swaps", ent, json={"taskId": task["id"], "developerId": world["dev_a_id"]}).json()
    # Creating again returns the same open swap.
    again = api.post("/role-swaps", ent, json={"taskId": task["id"], "developerId": world["dev_a_id"]})
    assert again.status_code == 200 and again.json()["id"] == swap["id"]
    wrong_side = api.post(f"/role-swaps/{swap['id']}/submit", world["dev_a"], json={"asRole": "entrepreneur_as_developer", "answers": ["a"]})
    assert wrong_side.json()["code"] == "role_mismatch"
    assert api.get(f"/role-swaps/{swap['id']}", world["dev_b"]).status_code == 403
    assert "role_swap_pending" in [n["type"] for n in api.get("/notifications", world["dev_a"]).json()]


def test_confirm_only_after_submit_and_only_by_owner(api, world):
    ent, task = world["ent"], world["task"]
    swap = api.post("/role-swaps", ent, json={"taskId": task["id"], "developerId": world["dev_a_id"]}).json()
    from conftest import DEV_ANSWERS, ENT_ANSWERS

    api.post(f"/role-swaps/{swap['id']}/submit", ent, json={"asRole": "entrepreneur_as_developer", "answers": ENT_ANSWERS})
    api.post(f"/role-swaps/{swap['id']}/submit", world["dev_a"], json={"asRole": "developer_as_entrepreneur", "answers": DEV_ANSWERS})
    pilot = api.post("/pilots", ent, json={"taskId": task["id"], "developerId": world["dev_a_id"], "roleSwapId": swap["id"]}).json()
    assert pilot["kpi"] == GOOD_TASK["kpi"]

    r = api.post(f"/pilots/{pilot['id']}/confirm", ent)
    assert r.status_code == 409 and r.json()["code"] == "pilot_not_awaiting_confirm"
    assert api.post(f"/pilots/{pilot['id']}/submit", world["dev_b"]).status_code == 403
    assert api.post(f"/pilots/{pilot['id']}/submit", world["dev_a"]).json()["status"] == "awaiting_confirm"

    other_ent = api.user("other@example.com", "entrepreneur")
    assert api.post(f"/pilots/{pilot['id']}/confirm", other_ent).json()["code"] == "not_task_owner"

    assert [p["id"] for p in api.get("/pilots", world["dev_a"]).json()] == [pilot["id"]]
    assert [p["id"] for p in api.get("/pilots", ent).json()] == [pilot["id"]]
    assert api.get("/pilots", world["dev_b"]).json() == []


def test_key_needs_numeric_kpi(api, world):
    ent = world["ent"]
    t = api.post("/tasks", ent, json={**GOOD_TASK, "title": "Боль без цифр", "industry": "hr", "pain": "Новички задают много вопросов HR", "kpi": "чтобы стало лучше"}).json()
    api.post(f"/tasks/{t['id']}/publish", ent)
    pilot = start_pilot(api, world, world["dev_b"], world["dev_b_id"], task_id=t["id"])
    body = api.post(f"/pilots/{pilot['id']}/confirm", ent).json()
    assert body["pilot"]["status"] == "confirmed" and body["key"] is None
