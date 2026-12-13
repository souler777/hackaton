import os

os.environ["AI_PROVIDER"] = "mock"
os.environ["SEED_DEMO"] = "false"
# Never touch real services from tests, whatever backend/.env says.
for _var in ("INFRON_API_KEY", "GIGACHAT_AUTH_KEY", "SMTP_HOST", "GITHUB_TOKEN"):
    os.environ[_var] = ""
os.environ["MAGIC_LINK_DEV_RETURN"] = "true"
os.environ["OSV_ENABLED"] = "false"
# Tests move the clock by days; keep access tokens valid across the shifts.
os.environ["JWT_ACCESS_TTL_MINUTES"] = str(60 * 24 * 365)

import pytest
from fastapi.testclient import TestClient

from app.core import clock
from app.core.config import Settings, get_settings
from app.main import create_app
from app.services.ai import get_ai

get_settings.cache_clear()
get_ai.cache_clear()


class Api:
    """Thin wrapper: api.post(path, token, json=...) with the /api/v1 prefix and bearer auth."""

    def __init__(self, client: TestClient):
        self.c = client

    def _h(self, token: str | None) -> dict:
        return {"Authorization": f"Bearer {token}"} if token else {}

    def get(self, path, token=None, **kw):
        return self.c.get(f"/api/v1{path}", headers=self._h(token), **kw)

    def post(self, path, token=None, **kw):
        return self.c.post(f"/api/v1{path}", headers=self._h(token), **kw)

    def patch(self, path, token=None, **kw):
        return self.c.patch(f"/api/v1{path}", headers=self._h(token), **kw)

    def delete(self, path, token=None, **kw):
        return self.c.delete(f"/api/v1{path}", headers=self._h(token), **kw)

    def user(self, email: str, role: str, work_format: str = "solo", name: str | None = None) -> str:
        r = self.post("/auth/register", json={"email": email, "password": "secret123", "displayName": name or email.split("@")[0]})
        assert r.status_code == 201, r.text
        token = r.json()["accessToken"]
        r = self.patch("/auth/me/onboarding", token, json={"role": role, "workFormat": work_format})
        assert r.status_code == 200, r.text
        return token


@pytest.fixture(autouse=True)
def _files_dir(tmp_path, monkeypatch):
    from app.services import files

    monkeypatch.setattr(files, "root", lambda: (tmp_path / "files").resolve())


@pytest.fixture
def client(tmp_path):
    from app.core.passwords import login_guard

    clock.reset()
    login_guard.reset()
    settings = Settings(DATABASE_URL=f"sqlite+aiosqlite:///{(tmp_path / 'test.db').as_posix()}", SEED_DEMO=False)
    with TestClient(create_app(settings)) as c:
        yield c
    clock.reset()


@pytest.fixture
def api(client) -> Api:
    return Api(client)


GOOD_TASK = {
    "title": "Авторазбор претензий клиентов",
    "industry": "ритейл",
    "pain": "Операторы тратят 4 часа в день на ручной разбор жалоб",
    "constraints": "1 неделя, без доступа к ПДн, интеграция с CRM",
    "expectedResult": "Пилот 2 недели, бюджет до 120 тыс. ₽, черновик классификатора",
    "kpi": "accuracy ≥ 80% на 50 размеченных кейсах",
}

ENT_ANSWERS = ["Разметил бы 50 жалоб и посчитал accuracy классификатора", "Начал бы без интеграции с CRM, на выгрузке жалоб"]
DEV_ANSWERS = ["Операторы теряют 4 часа в день на разбор жалоб клиентов", "Приму пилот, если accuracy на 50 кейсах не ниже 80%"]


@pytest.fixture
def world(api):
    """Entrepreneur with a published task, two developers (dev A with a relevant proof)."""
    ent = api.user("ent@example.com", "entrepreneur", "company")
    dev_a = api.user("a@example.com", "developer", name="Dev A")
    dev_b = api.user("b@example.com", "developer", name="Dev B")
    api.post("/developers/me/proofs", dev_a, json={"kind": "project", "title": "Классификатор жалоб для ритейла", "note": "NLP, разбор претензий"})
    api.post("/developers/me/expertise/recompute", dev_a)
    task = api.post("/tasks", ent, json=GOOD_TASK).json()
    assert api.post(f"/tasks/{task['id']}/publish", ent).status_code == 200
    return {
        "ent": ent,
        "dev_a": dev_a,
        "dev_b": dev_b,
        "dev_a_id": api.get("/developers/me", dev_a).json()["id"],
        "dev_b_id": api.get("/developers/me", dev_b).json()["id"],
        "task": api.get(f"/tasks/{task['id']}", ent).json(),
    }


def start_pilot(api: Api, w: dict, dev_token: str, dev_id: str, task_id: str | None = None) -> dict:
    """Role-swap (both sides pass) → pilot → submit. Returns the pilot."""
    task_id = task_id or w["task"]["id"]
    swap = api.post("/role-swaps", w["ent"], json={"taskId": task_id, "developerId": dev_id})
    assert swap.status_code == 201, swap.text
    sid = swap.json()["id"]
    assert api.post(f"/role-swaps/{sid}/submit", w["ent"], json={"asRole": "entrepreneur_as_developer", "answers": ENT_ANSWERS}).status_code == 200
    r = api.post(f"/role-swaps/{sid}/submit", dev_token, json={"asRole": "developer_as_entrepreneur", "answers": DEV_ANSWERS})
    assert r.json()["status"] == "passed", r.text
    pilot = api.post("/pilots", w["ent"], json={"taskId": task_id, "developerId": dev_id, "roleSwapId": sid})
    assert pilot.status_code == 201, pilot.text
    pid = pilot.json()["id"]
    assert api.post(f"/pilots/{pid}/submit", dev_token).status_code == 200
    return api.get(f"/pilots/{pid}", w["ent"]).json()
