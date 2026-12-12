"""Fixes after the production QA report (keyru-full-report.md, 12.12.2026)."""

from conftest import GOOD_TASK


def test_weak_passwords_are_refused(api):
    for pw in ("123456", "12345678", "abcdefgh", "password1"):
        r = api.post("/auth/register", json={"email": f"w{len(pw)}{pw[:2]}@example.com", "password": pw})
        assert r.status_code == 422, pw
        body = r.json()
        assert body["code"] == "validation_error"
        # Readable message, no echo of the input and no pydantic internals.
        assert body["detail"]["fields"][0]["field"] == "password"
        assert "input" not in str(body) and "ctx" not in str(body)
    assert api.post("/auth/register", json={"email": "ok@example.com", "password": "strong1pass"}).status_code == 201


def test_login_is_throttled_after_five_failures(api):
    api.post("/auth/register", json={"email": "victim@example.com", "password": "right1pass"})
    for _ in range(5):
        assert api.post("/auth/login", json={"email": "victim@example.com", "password": "wrong"}).status_code == 401
    r = api.post("/auth/login", json={"email": "victim@example.com", "password": "right1pass"})
    assert r.status_code == 429 and r.json()["code"] == "too_many_attempts"
    # Another account is not affected.
    api.post("/auth/register", json={"email": "other@example.com", "password": "right1pass"})
    assert api.post("/auth/login", json={"email": "other@example.com", "password": "right1pass"}).status_code == 200


def test_me_has_developer_id_and_profile_is_editable(api):
    dev = api.user("d@example.com", "developer")
    me = api.get("/auth/me", dev).json()
    assert me["developerId"] and me["developerId"].startswith("dev-") and me["developerId"] != me["id"]
    ent = api.user("e@example.com", "entrepreneur", "company")
    r = api.patch("/auth/me", ent, json={"displayName": "Анна Соколова", "companyName": "ООО «Ромашка»", "phone": "+7 900 000-00-00"})
    assert r.status_code == 200
    me = api.get("/auth/me", ent).json()
    assert me["displayName"] == "Анна Соколова" and me["companyName"] == "ООО «Ромашка»" and me["developerId"] is None
    # Role and verification are not editable through the profile.
    api.patch("/auth/me", ent, json={"companyVerified": True, "role": "developer"})
    me = api.get("/auth/me", ent).json()
    assert me["role"] == "entrepreneur"


def test_task_review_is_stable_and_budget_is_kept(api):
    ent = api.user("e2@example.com", "entrepreneur")
    task = api.post("/tasks", ent, json={**GOOD_TASK, "budget": 120000}).json()
    assert task["budget"] == 120000
    reviews = [api.post(f"/tasks/{task['id']}/ai-review", ent).json() for _ in range(3)]
    assert len({(r["qualityScore"], r["unrealistic"], tuple(r["aiFlags"])) for r in reviews}) == 1
    assert reviews[0]["scores"]["quality"] == reviews[0]["qualityScore"]


def test_more_detail_never_lowers_quality(api):
    ent = api.user("e3@example.com", "entrepreneur")
    task = api.post("/tasks", ent, json={"title": "Отчёты", "industry": "ритейл", "pain": "Долго готовим отчёты"}).json()
    q0 = api.post(f"/tasks/{task['id']}/ai-review", ent).json()["qualityScore"]
    api.patch(f"/tasks/{task['id']}", ent, json={"kpi": "Отчёт готов за 1 час вместо 2 дней на 20 заказах"})
    q1 = api.post(f"/tasks/{task['id']}/ai-review", ent).json()["qualityScore"]
    api.patch(f"/tasks/{task['id']}", ent, json={"expectedResult": "Срок 3 недели, на выходе рабочий сервис", "budget": 150000})
    q2 = api.post(f"/tasks/{task['id']}/ai-review", ent).json()["qualityScore"]
    assert q0 < q1 < q2


def test_rewrite_suggests_only_for_requested_fields(api):
    ent = api.user("e4@example.com", "entrepreneur")
    task = api.post("/tasks", ent, json={"title": "Отчёты", "pain": "Долго готовим отчёты", "expectedResult": "бюджет миллион долларов"}).json()
    items = api.post("/ai/task-rewrite", ent, json={"taskId": task["id"], "fields": ["kpi", "expectedResult"]}).json()["suggestions"]
    assert items and {i["field"] for i in items} <= {"kpi", "expectedResult"}
    cond = next(i for i in items if i["field"] == "expectedResult")
    assert "миллион долларов" in cond["suggestion"]  # the user's own fact is kept


def test_forced_publish_is_marked(api):
    ent = api.user("e5@example.com", "entrepreneur")
    task = api.post("/tasks", ent, json={"title": "Бот", "pain": ""}).json()
    assert api.post(f"/tasks/{task['id']}/publish", ent).json()["code"] == "task_unrealistic"
    published = api.post(f"/tasks/{task['id']}/publish", ent, params={"force": "true"}).json()
    assert published["status"] == "published" and published["publishedForced"] is True
    good = api.post("/tasks", ent, json=GOOD_TASK).json()
    assert api.post(f"/tasks/{good['id']}/publish", ent).json()["publishedForced"] is False


def test_new_developer_with_verified_profile_appears_in_matches(api):
    ent = api.user("e6@example.com", "entrepreneur")
    dev = api.user("d6@example.com", "developer")
    dev_id = api.get("/auth/me", dev).json()["developerId"]
    api.post("/developers/me/proofs", dev, json={"kind": "repo", "title": "LLM-ассистент для поддержки", "note": "RAG, промпты, GPT"})
    api.post("/developers/me/expertise/recompute", dev)
    task = api.post("/tasks", ent, json=GOOD_TASK).json()
    api.post(f"/tasks/{task['id']}/publish", ent)
    matches = api.get(f"/tasks/{task['id']}/matches", ent).json()
    assert dev_id in [m["developerId"] for m in matches]


def test_expertise_is_the_same_for_the_same_proofs(api):
    results = []
    for n in range(2):
        dev = api.user(f"same{n}@example.com", "developer")
        for title in ("fastapi/fastapi", "langchain-ai/langchain", "huggingface/transformers"):
            api.post("/developers/me/proofs", dev, json={"kind": "repo", "title": title, "url": f"https://github.com/{title}"})
        cats = api.post("/developers/me/expertise/recompute", dev).json()
        results.append(sorted((c["name"], c["score"], c["verdict"]) for c in cats))
    assert results[0] == results[1]
