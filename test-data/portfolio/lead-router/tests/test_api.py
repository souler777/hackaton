from fastapi.testclient import TestClient

from app.bitrix import BitrixClient, BitrixError
from app.main import create_app
from app.models import Department
from app.router import Router


class FailingBitrix(BitrixClient):
    def create_lead(self, lead):
        raise BitrixError("down")


def client(**kwargs) -> TestClient:
    return TestClient(create_app(**kwargs))


def test_health_reports_dry_run():
    assert client(bitrix=BitrixClient(webhook_url="")).get("/health").json() == {"status": "ok", "bitrix": False}


def test_lead_is_classified_routed_and_counted():
    api = client(router=Router({Department.claims: ["smirnova"]}), bitrix=BitrixClient(webhook_url=""))
    response = api.post("/leads", json={"channel": "email", "text": "Срочно: груз повреждён, оформляем претензию"})
    assert response.status_code == 201
    lead = response.json()
    assert lead["classification"]["department"] == "claims"
    assert lead["classification"]["priority"] == "high"
    assert lead["assignee"] == "smirnova"

    assert api.post(f"/leads/{lead['id']}/answered").status_code == 200
    stats = api.get("/stats").json()
    assert stats["total"] == 1 and stats["answered"] == 1 and stats["lost"] == 0


def test_crm_outage_does_not_lose_the_lead():
    api = client(bitrix=FailingBitrix(webhook_url="https://example.invalid"))
    assert api.post("/leads", json={"channel": "site", "text": "Нужна доставка на склад"}).status_code == 201
    assert len(api.get("/leads").json()) == 1


def test_validation_and_not_found():
    api = client(bitrix=BitrixClient(webhook_url=""))
    assert api.post("/leads", json={"channel": "fax", "text": "привет"}).status_code == 422
    assert api.post("/leads/lead-missing/answered").status_code == 404
