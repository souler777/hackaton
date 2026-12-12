# Архитектура и структура

Продуктовый обзор: [product.md](./product.md). Домен: [domain.md](./domain.md). Стык: [integration.md](./integration.md).

## Репозиторий

```
.
├── README.md
├── docs/                 # ветка docs (контракт + продукт)
│   ├── product.md        # функционал, киллеры, монетизация
│   ├── integration.md    # стык фронт↔бэк
│   ├── architecture.md   # этот файл
│   ├── domain.md
│   ├── api.md
│   ├── openapi.yaml
│   ├── frontend-phases.md
│   └── checkpoints/      # ворды к продуктовому/тех чек-поинту
├── frontend/             # ветка front
│   ├── pages/
│   ├── layouts/
│   ├── components/
│   ├── stores/
│   ├── mocks/
│   └── types/models.ts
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
| `frontend` (Nuxt 4) | 3000 | UI, Pinia; ходит в REST |
| `backend` (FastAPI) | 8000 | Auth, задачи, пилоты, ключи, матчинг, AI-прокси |
| PostgreSQL | 5432 | Персистентность |

На хакатоне допустимы in-memory / SQLite вместо Postgres, если схема совпадает с `docs/api.md`.

## Стек и почему так

| Слой | Выбор | Зачем |
|------|--------|------|
| Frontend | Nuxt 4, Vue 3, Pinia | Быстро собрать два кабинета и много экранов |
| Backend | FastAPI, Pydantic | Быстрый REST, схемы, удобно стыковать AI |
| DB | PostgreSQL | Связи task → pilot → key и статусы доступа |
| Контракт | OpenAPI | Фронт и бэк не спорят о полях |
| AI | мок → **Infron** (OpenAI-compatible) | Ключ только на бэке; модель можно сменить |

**Не тащим** Go/микросервисы на хакатоне — лишняя сложность.

## Frontend ownership

Полные фазы: [frontend-phases.md](./frontend-phases.md).

| Зона | Владелец |
|------|----------|
| `pages/auth`, `onboarding`, `entrepreneur/**` | Customer |
| `pages/developer/**`, `pages/developers/**` | Dev |
| `components/domain/task`, `match` | Customer |
| `components/domain/expertise`, `keys`, `proof` | Dev |
| `stores/auth`, `stores/tasks` | Customer пишет; Dev читает auth |
| `stores/developer`, `stores/keys` | Dev (`grantFromPilot` после confirm KPI) |
| `layouts/`, `components/ui/` | Shared |

## Backend ownership (ориентир)

| Модуль | Зона |
|--------|------|
| `api/v1/auth.py` | регистрация, логин, онбординг |
| `api/v1/tasks.py` | ТЗ / roadmap / publish / freeze / expiry |
| `api/v1/developers.py` | профиль, proofs, категории |
| `api/v1/matching.py` | подбор / заказы / access по ключам |
| `api/v1/pilots.py` | пилоты, рокировка, confirm KPI |
| `api/v1/keys.py` | выдача, AFK-предупреждение, revoke |
| `api/v1/ai.py` (или `services/ai.py`) | прокси к Infron / мок |
| `services/keys.py` | бизнес-правила ключа (14 дней, не продаётся) |

## AI

- Вызовы **только с backend**.
- Env: `AI_PROVIDER=mock|infron`, `INFRON_API_KEY`, `INFRON_BASE_URL=https://api.infron.ai/v1`.
- Места: вердикт ТЗ, подсказки roadmap, разбор демок, пакет вопросов в чат, перевод формулировок.
- Решение «выдать ключ» **не** отдаём модели — только серверные правила после confirm.

## Синхронизация фронт ↔ бэк

1. Меняешь контракт → `docs/openapi.yaml` + `docs/api.md` (ветка `docs`).
2. Обновляй `frontend/types/models.ts`.
3. Бэк — Pydantic 1:1 с OpenAPI.
4. Фронт: `mocks/*` → `$fetch(apiBase + ...)`.

## Env

```bash
# frontend/.env
NUXT_PUBLIC_API_BASE=http://localhost:8000/api/v1

# backend/.env
DATABASE_URL=postgresql+asyncpg://user:pass@localhost:5432/hackaton
JWT_SECRET=change-me
CORS_ORIGINS=http://localhost:3000
AI_PROVIDER=mock
INFRON_API_KEY=
INFRON_BASE_URL=https://api.infron.ai/v1
KEY_TTL_DAYS=14
KEY_AFK_DAYS=5
```
