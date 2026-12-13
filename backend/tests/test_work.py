"""Files in chats, work results with an AI look, developer works, live updates, voice input."""

import io
import zipfile

from conftest import start_pilot


def _zip() -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("app/main.py", "def run():\n    return 1\n")
    return buf.getvalue()


def test_chat_file_is_visible_only_to_participants(api, world):
    ent, dev, other = world["ent"], world["dev_a"], world["dev_b"]
    chat = api.post("/chats", ent, json={"taskId": world["task"]["id"], "developerId": world["dev_a_id"]}).json()
    r = api.post(f"/chats/{chat['id']}/files", ent, files={"file": ("спека.txt", "Выгрузка за 3 месяца".encode(), "text/plain")},
                 data={"text": "Вот данные"})
    assert r.status_code == 201, r.text
    msg = r.json()
    assert msg["file"]["name"] == "спека.txt" and msg["text"] == "Вот данные"
    history = api.get(f"/chats/{chat['id']}/messages", dev).json()
    assert history[-1]["file"]["id"] == msg["file"]["id"]
    got = api.get(f"/files/{msg['file']['id']}", dev)
    assert got.status_code == 200 and got.content == "Выгрузка за 3 месяца".encode()
    assert "attachment" in got.headers["content-disposition"] and got.headers["x-content-type-options"] == "nosniff"
    assert api.get(f"/files/{msg['file']['id']}", other).status_code == 403
    assert api.get(f"/files/{msg['file']['id']}").status_code == 401
    assert api.post(f"/chats/{chat['id']}/files", ent, files={"file": ("e.txt", b"", "text/plain")}).json()["code"] == "empty_file"


def test_deliverables_flow(api, world, monkeypatch):
    ent, dev = world["ent"], world["dev_a"]
    pilot = api.post("/pilots", ent, json={"taskId": world["task"]["id"], "developerId": world["dev_a_id"]}).json()
    pid = pilot["id"]

    # only the developer hands in, and either a file or a link
    assert api.post(f"/pilots/{pid}/deliverables", ent, data={"repoUrl": "https://github.com/a/b"}).json()["code"] == "not_pilot_developer"
    assert api.post(f"/pilots/{pid}/deliverables", dev, data={"note": "x"}).status_code == 422

    doc = api.post(
        f"/pilots/{pid}/deliverables", dev,
        files={"file": ("отчёт.md", "Классификатор жалоб: accuracy 84% на 50 кейсах, разбор 4 часа → 30 минут".encode(), "text/markdown")},
        data={"note": "Отчёт по результатам"},
    ).json()
    repo = api.post(f"/pilots/{pid}/deliverables", dev, data={"repoUrl": "https://github.com/owner/demo"}).json()
    assert doc["kind"] == "file" and repo["kind"] == "repo" and doc["aiStatus"] == "none"
    items = api.get(f"/pilots/{pid}/deliverables", ent).json()
    assert [i["id"] for i in items] == [doc["id"], repo["id"]]
    assert api.get(f"/pilots/{pid}/deliverables", world["dev_b"]).status_code == 404

    # the result lands in the chat as a message with the file
    chat = api.get("/chats", ent).json()[0]
    history = api.get(f"/chats/{chat['id']}/messages", ent).json()
    assert any(h.get("file") and h["file"]["id"] == doc["file"]["id"] for h in history)

    # AI look at a document: compared with the goal of the work
    reviewed = api.post(f"/deliverables/{doc['id']}/review", ent).json()
    assert reviewed["aiStatus"] == "done" and "coveragePercent" in reviewed["aiSummary"]

    # an unreadable format says so instead of guessing
    img = api.post(f"/pilots/{pid}/deliverables", dev, files={"file": ("pic.png", b"\x89PNG" + b"0" * 200, "image/png")}).json()
    bad = api.post(f"/deliverables/{img['id']}/review", ent).json()
    assert bad["aiStatus"] == "failed" and "формат" in bad["aiSummary"]["error"]

    # a ZIP goes to a code review that is private and not counted as skill evidence
    from app.services.code_review import pipeline

    async def no_run(*a, **k):
        return None

    monkeypatch.setattr(pipeline, "run", no_run)
    z = api.post(f"/pilots/{pid}/deliverables", dev, files={"file": ("result.zip", _zip(), "application/zip")}).json()
    started = api.post(f"/deliverables/{z['id']}/review", ent).json()
    assert started["aiStatus"] == "running" and started["reviewId"]
    review = api.get(f"/code-reviews/{started['reviewId']}", ent).json()
    assert review["purpose"] == "deliverable" and review["pilotId"] == pid
    assert api.get(f"/code-reviews/{started['reviewId']}").status_code == 404
    assert api.get(f"/code-reviews/{started['reviewId']}", world["dev_b"]).status_code == 404
    assert all(r["purpose"] == "profile" for r in api.get("/developers/me/code-reviews", dev).json())

    # closed work: no more results
    api.post(f"/pilots/{pid}/submit", dev)
    api.post(f"/pilots/{pid}/confirm", ent)
    assert api.post(f"/pilots/{pid}/deliverables", dev, data={"repoUrl": "https://github.com/a/b"}).json()["code"] == "pilot_closed"


def test_developer_works_on_the_profile(api, world):
    ent, dev, dev_id = world["ent"], world["dev_a"], world["dev_a_id"]
    pilot = start_pilot(api, world, dev, dev_id)
    assert api.get(f"/developers/{dev_id}/works").json() == []
    mine = api.get("/developers/me/works", dev).json()
    assert [w["status"] for w in mine] == ["awaiting_confirm"]
    api.post(f"/pilots/{pilot['id']}/confirm", ent)
    public = api.get(f"/developers/{dev_id}/works").json()
    assert len(public) == 1 and public[0]["taskTitle"] == world["task"]["title"] and public[0]["status"] == "confirmed"
    assert api.get("/developers/dev-nope/works").status_code == 404


def test_updates_signature_changes_when_work_starts(api, world):
    ent, dev = world["ent"], world["dev_a"]
    before = api.get("/me/updates", dev).json()
    assert api.get("/me/updates", dev).json()["signature"] == before["signature"]
    api.post("/pilots", ent, json={"taskId": world["task"]["id"], "developerId": world["dev_a_id"]})
    after = api.get("/me/updates", dev).json()
    assert after["signature"] != before["signature"] and after["notificationsUnread"] > before["notificationsUnread"]
    assert after["lastNotification"]


def test_transcribe(api, world, monkeypatch):
    from app.services import voice

    class S:
        INFRON_API_KEY = ""
        TRANSCRIBE_MAX_MB = 1
        TRANSCRIBE_PER_HOUR = 2
        INFRON_BASE_URL = "http://infron.invalid"
        WHISPER_MODEL = "openai/whisper-1/audio-to-text"

    monkeypatch.setattr(voice, "get_settings", lambda: S)
    audio = {"audio": ("v.webm", b"0" * 5000, "audio/webm")}
    assert api.post("/ai/transcribe", world["ent"], files=audio).json()["code"] == "transcribe_unavailable"
    S.INFRON_API_KEY = "test"

    class Resp:
        def raise_for_status(self):
            pass

        def json(self):
            return {"text": "Нужно сократить время отчётов"}

    class Client:
        def __init__(self, *a, **k):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *a):
            return False

        async def post(self, *a, **k):
            assert k["data"]["model"] == S.WHISPER_MODEL
            return Resp()

    monkeypatch.setattr(voice.httpx, "AsyncClient", Client)
    voice._calls.clear()
    assert api.post("/ai/transcribe", world["ent"], files=audio).json() == {"text": "Нужно сократить время отчётов"}
    assert api.post("/ai/transcribe", world["ent"], files={"audio": ("v.webm", b"0" * 10, "audio/webm")}).json()["code"] == "audio_too_short"
    api.post("/ai/transcribe", world["ent"], files=audio)
    assert api.post("/ai/transcribe", world["ent"], files=audio).json()["code"] == "too_many_requests"
    assert api.post("/ai/transcribe", files=audio).status_code == 401
