# Архитектура и структура

## Production

| Сервис | URL |
|--------|-----|
| API | https://www.dartyr.fun/sintez/api/v1 |
| Swagger | https://www.dartyr.fun/sintez/docs |
| OpenAPI | https://www.dartyr.fun/sintez/openapi.json |
| Frontend | Vercel (env `NUXT_PUBLIC_API_BASE` → prod API) |

Nginx отдаёт бэк под префиксом `/sintez` (`ROOT_PATH=/sintez` на деплое).

## Репозиторий

```
.
├── README.md
├── TEAM.md
├── docs/                      # контракт (ветка docs)
│   ├── product.md
│   ├── architecture.md        # этот файл
│   ├── domain.md
│   ├── api.md
│   ├── openapi.yaml           # = живой хост (синхронизировать с /sintez/openapi.json)
│   ├── integration.md
│   ├── frontend-phases.md
│   └── checkpoints/*.docx
├── frontend/                  # ветка front
│   ├── composables/useApi.ts  # клиент + JWT refresh
│   ├── pages/
│   ├── layouts/
│   ├── components/
│   ├── stores/
│   ├── mocks/                 # fallback, где API ещё не подключён
│   ├── plugins/               # auth hydrate, PWA
│   ├── public/                # PWA manifest / icons / sw
│   └── types/models.ts
└── backend/                   # ветка back (локальные stubs)
    ├── app/
    │   ├── main.py
    │   ├── api/v1/
    │   ├── schemas/
    │   └── services/          # на prod: AI / keys rules
    ├── .env.example
    └── requirements.txt
```

## Сервисы

| Сервис | Порт / хост | Ответственность |
|--------|-------------|-----------------|
| `frontend` (Nuxt) | 3000 / Vercel | UI, Pinia; REST через `useApi` |
| `backend` (FastAPI) | 8000 / dartyr.fun | Auth, CRUD, матчинг, ключи, роль-своп, AI (Infron) |
| PostgreSQL | 5432 (prod) | Персистентность |

На хакатоне локально допустимы in-memory / SQLite stubs — **shape** должен совпадать с `docs/openapi.yaml`. Полный контракт уже крутится на prod.

## Frontend ownership

Кратко — таблица ниже. Фазы: [frontend-phases.md](./frontend-phases.md).

| Зона | Владелец |
|------|----------|
| `pages/auth`, `onboarding`, `entrepreneur/**` | Customer |
| `pages/developer/**`, `pages/developers/**` | Dev |
| `components/domain/task`, `match` | Customer |
| `components/domain/expertise`, `keys`, `proof` | Dev |
| `stores/auth`, `stores/tasks`, `composables/useApi` | Customer пишет; Dev читает auth |
| `stores/developer`, `stores/keys` | Dev (`grantFromPilot` → позже ответ API confirm) |
| `layouts/`, `components/ui/` | Shared |

## Backend ownership

| Модуль | Зона |
|--------|------|
| `api/v1/auth.py` | регистрация, логин, онбординг |
| `api/v1/tasks.py` | ТЗ / roadmap / publish / freeze |
| `api/v1/developers.py` | профиль, proofs, категории |
| `api/v1/matching.py` + orders | подбор / лента заказов |
| `api/v1/pilots.py` | пилоты, confirm KPI → Key |
| `api/v1/keys.py` | ключи, touch, revoke |
| role-swaps / ai | рокировка; AI-ассистенты подписки |
| admin / moderation | очередь демо + чат; роли support/moderator |
| chat | сообщения; risk lexicon; эскалация ≥60% |
| `services/*` | Infron, ключ (TTL 14 / AFK 5), risk scan |

## Синхронизация фронт ↔ бэк

1. Меняешь контракт → `docs/openapi.yaml` + `docs/api.md` (+ domain/product при правилах).
2. Сверяй с живым `https://www.dartyr.fun/sintez/openapi.json`.
3. Обновляй `frontend/types/models.ts`.
4. Бэк (Pydantic) 1:1 с OpenAPI.
5. Фронт: stores через `useApi()`; mocks только как fallback.

Подробнее: [integration.md](./integration.md).

## Env

```bash
# frontend/.env
NUXT_PUBLIC_API_BASE=https://www.dartyr.fun/sintez/api/v1
# локальные stubs:
# NUXT_PUBLIC_API_BASE=http://localhost:8000/api/v1

# backend/.env
DATABASE_URL=sqlite+aiosqlite:///./hackaton.db
# prod: postgresql+asyncpg://...
JWT_SECRET=change-me-in-prod
CORS_ORIGINS=http://localhost:3000,http://127.0.0.1:3000
# + vercel origin при деплое фронта
ROOT_PATH=                 # prod: /sintez
AI_PROVIDER=infron         # или mock
INFRON_API_KEY=
INFRON_BASE_URL=https://api.infron.ai/v1
KEY_TTL_DAYS=14
KEY_AFK_DAYS=5
CHAT_RISK_ESCALATE_PCT=60
```

**Нельзя** класть `INFRON_API_KEY` в `NUXT_PUBLIC_*` или коммитить в `.env.example`.

Админка: отдельный раздел фронта (`pages/admin/**`) или отдельное приложение на тот же API `/admin/moderation/*`.
