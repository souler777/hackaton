"""Chat: the entrepreneur likes the pilot → confirm → chat with the developer."""

from conftest import start_pilot


def _types(api, token):
    return [n["type"] for n in api.get("/notifications", token).json()]


def test_confirm_opens_chat_and_messages_flow(api, world):
    ent, dev = world["ent"], world["dev_a"]
    pilot = start_pilot(api, world, dev, world["dev_a_id"])
    confirm = api.post(f"/pilots/{pilot['id']}/confirm", ent).json()
    chat_id = confirm["chatId"]
    assert chat_id and confirm["pilot"]["status"] == "confirmed"

    # The developer sees the chat with a system message and a notification.
    chats = api.get("/chats", dev).json()
    assert [c["id"] for c in chats] == [chat_id]
    c = chats[0]
    assert c["myRole"] == "developer" and c["taskId"] == world["task"]["id"] and c["pilotId"] == pilot["id"]
    assert c["entrepreneur"]["name"] and c["developer"]["id"] == world["dev_a_id"]
    assert c["lastMessage"]["senderRole"] == "system" and c["unreadCount"] == 1
    assert "chat_opened" in _types(api, dev)

    # Entrepreneur writes twice → one chat_message notification for the burst.
    m1 = api.post(f"/chats/{chat_id}/messages", ent, json={"text": "Результат понравился, обсудим внедрение?"})
    assert m1.status_code == 201 and m1.json()["mine"] is True and m1.json()["senderRole"] == "entrepreneur"
    api.post(f"/chats/{chat_id}/messages", ent, json={"text": "Когда удобно созвониться?"})
    assert _types(api, dev).count("chat_message") == 1
    assert api.get(f"/chats/{chat_id}", dev).json()["unreadCount"] == 3

    # Developer reads (history oldest first) and answers.
    history = api.get(f"/chats/{chat_id}/messages", dev, params={"markRead": "true"}).json()
    assert [h["senderRole"] for h in history] == ["system", "entrepreneur", "entrepreneur"]
    assert history[1]["mine"] is False
    assert api.get(f"/chats/{chat_id}", dev).json()["unreadCount"] == 0
    reply = api.post(f"/chats/{chat_id}/messages", dev, json={"text": "Завтра в 11 удобно."}).json()
    assert reply["senderRole"] == "developer"

    # Polling with a cursor returns only newer messages.
    newer = api.get(f"/chats/{chat_id}/messages", ent, params={"after": history[-1]["id"]}).json()
    assert [n["id"] for n in newer] == [reply["id"]]
    assert api.get(f"/chats/{chat_id}/messages", ent, params={"after": reply["id"]}).json() == []
    assert api.get(f"/chats/{chat_id}", ent).json()["unreadCount"] == 1
    assert api.post(f"/chats/{chat_id}/read", ent).status_code == 204
    assert api.get(f"/chats/{chat_id}", ent).json()["unreadCount"] == 0


def test_open_chat_for_active_pilot_is_idempotent(api, world):
    ent = world["ent"]
    swap = api.post("/role-swaps", ent, json={"taskId": world["task"]["id"], "developerId": world["dev_a_id"]}).json()
    from conftest import DEV_ANSWERS, ENT_ANSWERS

    api.post(f"/role-swaps/{swap['id']}/submit", ent, json={"asRole": "entrepreneur_as_developer", "answers": ENT_ANSWERS})
    api.post(f"/role-swaps/{swap['id']}/submit", world["dev_a"], json={"asRole": "developer_as_entrepreneur", "answers": DEV_ANSWERS})
    pilot = api.post("/pilots", ent, json={"taskId": world["task"]["id"], "developerId": world["dev_a_id"], "roleSwapId": swap["id"]}).json()

    first = api.post("/chats", ent, json={"pilotId": pilot["id"]})
    assert first.status_code == 201 and first.json()["myRole"] == "entrepreneur"
    again = api.post("/chats", ent, json={"pilotId": pilot["id"]})
    assert again.status_code == 200 and again.json()["id"] == first.json()["id"]

    # Confirm later reuses the same chat.
    api.post(f"/pilots/{pilot['id']}/submit", world["dev_a"])
    assert api.post(f"/pilots/{pilot['id']}/confirm", ent).json()["chatId"] == first.json()["id"]


def test_chat_access_rules(api, world):
    ent, dev, other = world["ent"], world["dev_a"], world["dev_b"]
    pilot = start_pilot(api, world, dev, world["dev_a_id"])
    chat_id = api.post(f"/pilots/{pilot['id']}/confirm", ent).json()["chatId"]

    assert api.get(f"/chats/{chat_id}", other).json()["code"] == "not_chat_participant"
    assert api.post(f"/chats/{chat_id}/messages", other, json={"text": "hi"}).status_code == 403
    assert api.get("/chats", other).json() == []
    assert api.post("/chats", dev, json={"pilotId": pilot["id"]}).json()["code"] == "role_required"
    stranger = api.user("stranger@example.com", "entrepreneur")
    assert api.post("/chats", stranger, json={"pilotId": pilot["id"]}).json()["code"] == "not_task_owner"
    assert api.post("/chats", ent, json={"pilotId": "nope"}).json()["code"] == "pilot_not_found"
    assert api.get("/chats/nope", ent).status_code == 404
    assert api.post(f"/chats/{chat_id}/messages", ent, json={"text": ""}).status_code == 422
    assert api.post(f"/chats/{chat_id}/messages", ent, json={"text": "   "}).json()["code"] == "empty_message"
    assert api.get(f"/chats/{chat_id}/messages", ent, params={"after": "msg-unknown"}).json()["code"] == "bad_cursor"


def test_failed_pilot_has_no_chat(api, world):
    pilot = start_pilot(api, world, world["dev_a"], world["dev_a_id"])
    api.post(f"/pilots/{pilot['id']}/fail", world["ent"])
    r = api.post("/chats", world["ent"], json={"pilotId": pilot["id"]})
    assert r.status_code == 409 and r.json()["code"] == "pilot_not_chattable"


def test_message_rate_limit(api, world):
    ent = world["ent"]
    pilot = start_pilot(api, world, world["dev_a"], world["dev_a_id"])
    chat_id = api.post(f"/pilots/{pilot['id']}/confirm", ent).json()["chatId"]
    for i in range(30):
        assert api.post(f"/chats/{chat_id}/messages", ent, json={"text": f"сообщение {i}"}).status_code == 201
    r = api.post(f"/chats/{chat_id}/messages", ent, json={"text": "ещё"})
    assert r.status_code == 429 and r.json()["code"] == "too_many_requests"
