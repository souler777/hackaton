"""The example files in backend/examples work end to end through the API."""

from pathlib import Path

from test_code_review import wait_done

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


def upload_tz(api, token, name):
    path = EXAMPLES / "tz" / name
    r = api.post("/tasks/upload", token, files={"file": (name, path.read_bytes(), "application/octet-stream")})
    assert r.status_code == 201, r.text
    return r.json()


def test_tz_examples_parse_and_publish(api):
    ent = api.user("e@example.com", "entrepreneur")
    expected = {
        "01-razbor-zhalob.txt": ("ритейл", "Accuracy"),
        "02-prognoz-sprosa.md": ("логистика", "MAPE"),
        "03-sverka-nakladnyh.docx": ("производство", "Сократить время"),
    }
    for name, (industry, kpi_start) in expected.items():
        t = upload_tz(api, ent, name)
        assert t["industry"] == industry and t["kpi"].startswith(kpi_start), (name, t)
        assert t["title"] and t["pain"] and t["constraints"] and t["expectedResult"]
        assert t["unrealistic"] is False, (name, t["aiFlags"])
        assert api.post(f"/tasks/{t['id']}/publish", ent).json()["status"] == "published"

    bad = upload_tz(api, ent, "04-hr-bot-plohoe-tz.txt")
    assert bad["unrealistic"] is True and "не задан измеримый результат" in bad["aiFlags"]
    r = api.post(f"/tasks/{bad['id']}/publish", ent)
    assert r.status_code == 400 and r.json()["code"] == "task_unrealistic"


def test_shop_bot_review_finds_planted_problems(api):
    dev = api.user("d@example.com", "developer")
    data = (EXAMPLES / "projects" / "shop-bot.zip").read_bytes()
    rid = api.post("/code-reviews/upload", dev, files={"file": ("shop-bot.zip", data, "application/zip")}, data={"consent": "true"}).json()["id"]
    r = wait_done(api, rid)
    assert r["status"] == "done", r
    rep = r["report"]
    assert rep["security"]["secrets"][0]["file"] == "app/main.py"
    assert rep["hotspots"][0]["function"] == "calc_discount" and rep["hotspots"][0]["complexity"] > 15
    ready = {i["item"]: i["ok"] for i in rep["productionReadiness"]}
    assert ready["Автотесты"] is False and ready["CI (автосборка и проверки)"] is False
    assert r["overallScore"] < 60
