"""Demo seed matches frontend mocks: dev-1 exclusive, dev-3 key locks churn for others."""

from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import create_app


def test_seed_demo(tmp_path):
    settings = Settings(DATABASE_URL=f"sqlite+aiosqlite:///{(tmp_path / 'seed.db').as_posix()}", SEED_DEMO=True)
    with TestClient(create_app(settings)) as c:
        def login(email):
            r = c.post("/api/v1/auth/login", json={"email": email, "password": "demo1234"})
            assert r.status_code == 200, r.text
            return {"Authorization": f"Bearer {r.json()['accessToken']}"}

        maxim, anna, demo = login("maxim@example.com"), login("anna@example.com"), login("demo@example.com")
        orders_m = {o["id"]: o for o in c.get("/api/v1/orders", headers=maxim).json()}
        orders_a = {o["id"]: o for o in c.get("/api/v1/orders", headers=anna).json()}
        assert orders_m["task-claims"]["access"] == "exclusive-you"
        assert orders_a["task-claims"]["access"] == "locked-by-other"
        assert orders_m["task-churn"]["access"] == "locked-by-other"
        assert orders_m["task-downtime"]["access"] == "open"

        assert [k["id"] for k in c.get("/api/v1/keys/me", headers=maxim).json()] == ["key-claims"]
        assert c.get("/api/v1/developers/dev-1").json()["categories"]

        pilots = {p["id"]: p for p in c.get("/api/v1/pilots", headers=demo).json()}
        assert pilots["pilot-1"]["status"] == "awaiting_confirm"
        confirm = c.post("/api/v1/pilots/pilot-1/confirm", headers=demo).json()
        assert confirm["key"]["holderDeveloperId"] == "dev-3" and confirm["key"]["daysLeft"] == 14
