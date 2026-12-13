"""Chat instead of the role swap: the entrepreneur writes from the matches, the developer replies to an order,
work starts from the chat, and status changes land in the same chat."""

from conftest import start_pilot


def _types(api, token):
    return [n["type"] for n in api.get("/notifications", token).json()]


def test_chat_from_matches_to_confirmed_work(api, world):
    ent, dev, task_id, dev_id = world["ent"], world["dev_a"], world["task"]["id"], world["dev_a_id"]

    first = api.post("/chats", ent, json={"taskId": task_id, "developerId": dev_id})
    assert first.status_code == 201 and first.json()["myRole"] == "entrepreneur"
    chat_id = first.json()["id"]
    again = api.post("/chats", ent, json={"taskId": task_id, "developerId": dev_id})
    assert again.status_code == 200 and again.json()["id"] == chat_id

    # The developer sees the chat with a system line and gets one notification.
    chats = api.get("/chats", dev).json()
    assert [c["id"] for c in chats] == [chat_id]
    c = chats[0]
    assert c["myRole"] == "developer" and c["taskId"] == task_id and c["pilotId"] is None
    assert c["taskStatus"] in ("published", "matching") and c["pilotStatus"] is None
    assert c["lastMessage"]["senderRole"] == "system" and c["unreadCount"] == 1
    assert "chat_opened" in _types(api, dev)

    # Two messages in a row → one chat_message notification for the burst.
    m1 = api.post(f"/chats/{chat_id}/messages", ent, json={"text": "Здравствуйте! Возьмётесь за задачу?"})
    assert m1.status_code == 201 and m1.json()["mine"] is True and m1.json()["senderRole"] == "entrepreneur"
    api.post(f"/chats/{chat_id}/messages", ent, json={"text": "Данные дадим в понедельник."})
    assert _types(api, dev).count("chat_message") == 1
    assert api.get(f"/chats/{chat_id}", dev).json()["unreadCount"] == 3

    history = api.get(f"/chats/{chat_id}/messages", dev, params={"markRead": "true"}).json()
    assert [h["senderRole"] for h in history] == ["system", "entrepreneur", "entrepreneur"]
    assert api.get(f"/chats/{chat_id}", dev).json()["unreadCount"] == 0
    reply = api.post(f"/chats/{chat_id}/messages", dev, json={"text": "Да, начну во вторник."}).json()
    newer = api.get(f"/chats/{chat_id}/messages", ent, params={"after": history[-1]["id"]}).json()
    assert [n["id"] for n in newer] == [reply["id"]]
    assert api.post(f"/chats/{chat_id}/read", ent).status_code == 204

    # Work starts from the chat — no role swap needed.
    pilot = api.post("/pilots", ent, json={"taskId": task_id, "developerId": dev_id})
    assert pilot.status_code == 201, pilot.text
    pilot = pilot.json()
    after_start = api.get(f"/chats/{chat_id}", ent).json()
    assert after_start["pilotId"] == pilot["id"] and after_start["pilotStatus"] == "active"
    assert after_start["lastMessage"]["senderRole"] == "system"

    api.post(f"/pilots/{pilot['id']}/submit", dev)
    confirm = api.post(f"/pilots/{pilot['id']}/confirm", ent).json()
    assert confirm["chatId"] == chat_id and confirm["pilot"]["status"] == "confirmed"
    assert len(api.get("/chats", ent).json()) == 1


def test_developer_replies_to_an_open_order(api, world):
    ent, dev, task_id = world["ent"], world["dev_a"], world["task"]["id"]
    r = api.post("/chats", dev, json={"taskId": task_id})
    assert r.status_code == 201 and r.json()["myRole"] == "developer"
    assert r.json()["developer"]["id"] == world["dev_a_id"]
    assert "chat_opened" in _types(api, ent)
    assert api.post("/chats", dev, json={"taskId": task_id}).status_code == 200
    assert api.get("/chats", ent).json()[0]["myRole"] == "entrepreneur"


def test_no_chat_on_a_draft(api, world):
    draft = api.post("/tasks", world["ent"], json={"title": "Черновик"}).json()
    r = api.post("/chats", world["dev_a"], json={"taskId": draft["id"]})
    assert r.status_code == 409 and r.json()["code"] == "task_not_open"


def test_chat_access_rules(api, world):
    ent, dev, other = world["ent"], world["dev_a"], world["dev_b"]
    pilot = start_pilot(api, world, dev, world["dev_a_id"])
    chat_id = api.post(f"/pilots/{pilot['id']}/confirm", ent).json()["chatId"]

    assert api.get(f"/chats/{chat_id}", other).json()["code"] == "not_chat_participant"
    assert api.post(f"/chats/{chat_id}/messages", other, json={"text": "hi"}).status_code == 403
    assert api.get("/chats", other).json() == []
    assert api.post("/chats", dev, json={"pilotId": pilot["id"]}).json()["code"] == "not_task_owner"
    stranger = api.user("stranger@example.com", "entrepreneur")
    assert api.post("/chats", stranger, json={"pilotId": pilot["id"]}).json()["code"] == "not_task_owner"
    assert api.post("/chats", stranger, json={"taskId": world["task"]["id"], "developerId": world["dev_a_id"]}).json()["code"] == "not_task_owner"
    assert api.post("/chats", ent, json={"taskId": world["task"]["id"], "developerId": "dev-nope"}).json()["code"] == "developer_not_found"
    assert api.post("/chats", ent, json={"pilotId": "nope"}).json()["code"] == "pilot_not_found"
    assert api.get("/chats/nope", ent).status_code == 404
    assert api.post(f"/chats/{chat_id}/messages", ent, json={"text": ""}).status_code == 422
    assert api.post(f"/chats/{chat_id}/messages", ent, json={"text": "   "}).json()["code"] == "empty_message"
    assert api.get(f"/chats/{chat_id}/messages", ent, params={"after": "msg-unknown"}).json()["code"] == "bad_cursor"


def test_failed_work_keeps_the_chat_but_not_by_pilot(api, world):
    pilot = start_pilot(api, world, world["dev_a"], world["dev_a_id"])
    api.post(f"/pilots/{pilot['id']}/fail", world["ent"])
    r = api.post("/chats", world["ent"], json={"pilotId": pilot["id"]})
    assert r.status_code == 409 and r.json()["code"] == "pilot_not_chattable"
    # The conversation itself stays, with a status line about the failure.
    chats = api.get("/chats", world["ent"]).json()
    assert len(chats) == 1 and chats[0]["pilotStatus"] == "failed"


def test_message_rate_limit(api, world):
    ent = world["ent"]
    pilot = start_pilot(api, world, world["dev_a"], world["dev_a_id"])
    chat_id = api.post(f"/pilots/{pilot['id']}/confirm", ent).json()["chatId"]
    for i in range(30):
        assert api.post(f"/chats/{chat_id}/messages", ent, json={"text": f"сообщение {i}"}).status_code == 201
    r = api.post(f"/chats/{chat_id}/messages", ent, json={"text": "ещё"})
    assert r.status_code == 429 and r.json()["code"] == "too_many_requests"
