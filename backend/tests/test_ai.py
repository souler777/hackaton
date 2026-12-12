"""Smoke tests for the AI assistant endpoints."""

from conftest import start_pilot


def test_task_rewrite(api, world):
    r = api.post("/ai/task-rewrite", world["ent"], json={"taskId": world["task"]["id"]})
    assert r.status_code == 200, r.text
    assert isinstance(r.json()["suggestions"], list)


def test_demo_review(api, world):
    pilot = start_pilot(api, world, world["dev_a"], world["dev_a_id"])
    r = api.post(
        "/ai/demos/review",
        world["ent"],
        json={"pilotId": pilot["id"], "demoText": "accuracy 84% на 50 размеченных кейсах, классификатор жалоб"},
    )
    assert r.status_code == 200, r.text
    body = r.json()
    assert 0 <= body["coveragePercent"] <= 100
    assert isinstance(body["strengths"], list)
    assert isinstance(body["gaps"], list)
    assert isinstance(body["summary"], str)


def test_demo_review_empty(api, world):
    pilot = start_pilot(api, world, world["dev_a"], world["dev_a_id"])
    r = api.post(
        "/ai/demos/review",
        world["ent"],
        json={"pilotId": pilot["id"], "demoText": "", "demoUrl": "https://example.com/demo"},
    )
    assert r.status_code == 200, r.text
    assert r.json()["coveragePercent"] == 0


def test_pilot_weekly(api, world):
    pilot = start_pilot(api, world, world["dev_a"], world["dev_a_id"])
    r = api.post("/ai/pilot-weekly", world["ent"], json={"pilotId": pilot["id"]})
    assert r.status_code == 200, r.text
    body = r.json()
    assert isinstance(body["summary"], str)
    assert isinstance(body["askNext"], list)


def test_clarifying_questions(api, world):
    r = api.post("/ai/chat/clarifying-questions", world["dev_a"], json={"taskId": world["task"]["id"]})
    assert r.status_code == 200, r.text
    questions = r.json()["questions"]
    assert isinstance(questions, list) and questions
    assert all(isinstance(q, str) for q in questions)


def test_demo_preflight(api, world):
    r = api.post(
        "/ai/demos/preflight",
        world["dev_a"],
        json={"taskId": world["task"]["id"], "demoText": "accuracy 84% на 50 размеченных кейсах"},
    )
    assert r.status_code == 200, r.text
    assert "coveragePercent" in r.json()


def test_translate(api, world):
    r = api.post(
        "/ai/translate",
        world["dev_a"],
        json={"text": "latency 200 ms и accuracy 90%", "direction": "tech_to_business"},
    )
    assert r.status_code == 200, r.text
    assert "время ответа системы" in r.json()["text"]


def test_similar_pilots(api, world):
    r = api.post("/ai/similar-pilots", world["dev_a"], json={"taskId": world["task"]["id"]})
    assert r.status_code == 200, r.text
    assert isinstance(r.json()["items"], list)


def test_digest(api, world):
    r = api.post("/ai/digest", world["dev_a"])
    assert r.status_code == 200, r.text
    assert isinstance(r.json()["items"], list)


def test_role_checks(api, world):
    r = api.post("/ai/task-rewrite", world["dev_a"], json={"taskId": world["task"]["id"]})
    assert r.status_code == 403, r.text
    assert r.json()["code"] == "role_required"

    r = api.post(
        "/ai/translate",
        world["ent"],
        json={"text": "latency 200 ms", "direction": "tech_to_business"},
    )
    assert r.status_code == 403, r.text

    r = api.post("/ai/digest")
    assert r.status_code == 401, r.text
    assert r.json()["code"] == "not_authenticated"
