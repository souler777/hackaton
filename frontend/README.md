# Frontend

Ветка: `front`. Контракт API: `../docs/api.md`, `../docs/openapi.yaml`.

```bash
cd frontend
npm install
npm run dev
```

`NUXT_PUBLIC_API_BASE=http://localhost:8000/api/v1` (см. `docs/architecture.md`).

Пока бэк не подключён — данные из `mocks/`. Типы в `types/models.ts` = схемы OpenAPI.

Фазы и владение папками: [`docs/frontend-phases.md`](../docs/frontend-phases.md).
