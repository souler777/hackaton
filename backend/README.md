# Backend

FastAPI, контракт: `../docs/openapi.yaml` и `../docs/api.md`.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

- Swagger: http://localhost:8000/docs  
- OpenAPI JSON: http://localhost:8000/openapi.json  
- API prefix: `/api/v1`

Ветка: `back`. Пока in-memory stubs — заменить на БД без смены путей/схем.
