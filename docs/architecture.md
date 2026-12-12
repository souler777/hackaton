# Архитектура и структура

## Репозиторий

```
.
├── README.md
├── docs/                 # ветка docs (контракт)
│   ├── architecture.md   # этот файл
│   ├── domain.md
│   ├── api.md
│   ├── openapi.yaml
│   └── frontend-phases.md  # фазы фронта + ownership
├── frontend/             # ветка front
│   ├── pages/
│   ├── layouts/
│   ├── components/
│   ├── stores/
│   ├── mocks/            # временные данные до живого API
│   └── types/models.ts   # зеркало доменных типов (синхрон с API)
└── backend/              # ветка back
    ├── app/
    │   ├── main.py
    │   ├── api/v1/
    │   ├── models/
    │   ├── schemas/
    │   └── services/
    ├── alembic/
    └── requirements.txt
```

## Сервисы (прототип)

| Сервис | Порт | Ответственность |
|--------|------|-----------------|
| `frontend` (Nuxt) | 3000 | UI, Pinia; ходит в REST |
| `backend` (FastAPI) | 8000 | Auth, CRUD задач/пилотов/ключей, матчинг, AI-заглушки |
| PostgreSQL | 5432 | Персистентность |

На хакатоне допустимы in-memory / SQLite вместо Postgres, если схема совпадает с `docs/api.md`.

## Frontend ownership

Кратко — таблица ниже. **Полные фазы 0 / 1A / 1B / 2 / 3 и порядок коммитов:** [frontend-phases.md](./frontend-phases.md).

| Зона | Владелец |
|------|----------|
| `pages/auth`, `onboarding`, `entrepreneur/**` | Customer (elusive666999) |
| `pages/developer/**`, `pages/developers/**` | Dev (souler777) |
| `components/domain/task`, `match` | Customer |
| `components/domain/expertise`, `keys`, `proof` | Dev |
| `stores/auth`, `stores/tasks` | Customer пишет; Dev читает auth |
| `stores/developer`, `stores/keys` | Dev (`grantFromPilot` дергает Customer после confirm KPI) |
| `layouts/`, `components/ui/` | Shared, по договорённости |

## Backend ownership (ориентир)

| Модуль | Зона |
|--------|------|
| `api/v1/auth.py` | регистрация, логин, онбординг |
| `api/v1/tasks.py` | ТЗ / roadmap / publish |
| `api/v1/developers.py` | профиль, proofs, категории |
| `api/v1/matching.py` | подбор под задачу / заказы под экспертизу |
| `api/v1/pilots.py` | пилоты, confirm KPI |
| `api/v1/keys.py` | ключи на боль, revoke |
| `services/ai.py` | вердикты ТЗ / экспертности (мок или LLM) |
| `services/keys.py` | бизнес-правила ключа |

## Синхронизация фронт ↔ бэк

1. Меняешь контракт → правь `docs/openapi.yaml` + `docs/api.md` (ветка `docs` или PR в неё).
2. Обновляй `frontend/types/models.ts` под те же поля.
3. Бэк реализует схемы Pydantic 1:1 с OpenAPI.
4. Фронт переключает stores с `mocks/*` на `$fetch(apiBase + ...)`.

## Env

```bash
# frontend/.env
NUXT_PUBLIC_API_BASE=http://localhost:8000/api/v1

# backend/.env
DATABASE_URL=postgresql+asyncpg://user:pass@localhost:5432/hackaton
JWT_SECRET=change-me
CORS_ORIGINS=http://localhost:3000
AI_PROVIDER=mock
```
