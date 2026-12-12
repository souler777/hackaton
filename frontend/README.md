# Frontend

Ветка: `front`. Контракт: `../docs/api.md`, `../docs/openapi.yaml`, `../docs/integration.md`.

## API

По умолчанию — **production**:

```
NUXT_PUBLIC_API_BASE=https://www.dartyr.fun/sintez/api/v1
```

| | URL |
|--|-----|
| Swagger | https://www.dartyr.fun/sintez/docs |
| OpenAPI | https://www.dartyr.fun/sintez/openapi.json |

Локальные stubs: в `.env` поставьте `http://localhost:8000/api/v1`.

Клиент: `composables/useApi.ts` (JWT + refresh).  
Уже через API: auth, onboarding, tasks (list/create/patch/ai-review/publish).  
Остальное — `mocks/` с fallback. Типы: `types/models.ts`.

```bash
cd frontend
cp .env.example .env
npm install
npm run dev
```

Деплой фронта: **Vercel** (задайте `NUXT_PUBLIC_API_BASE` в env проекта).

Фазы и ownership: [`docs/frontend-phases.md`](../docs/frontend-phases.md).
