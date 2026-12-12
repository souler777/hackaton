# Синтез (hackaton)

Публичный репозиторий: https://github.com/souler777/hackaton.

Платформа: предприниматель формулирует боль и KPI → матчинг разработчиков → рокировка → пилот → подтверждение KPI → **ключ на боль** (14 дней exclusive, AFK 5 дней).

## Production

| Что | URL |
|-----|-----|
| API | https://www.dartyr.fun/sintez/api/v1 |
| Swagger | https://www.dartyr.fun/sintez/docs |
| OpenAPI JSON | https://www.dartyr.fun/sintez/openapi.json |
| Health | https://www.dartyr.fun/sintez/health |

Фронт по умолчанию ходит в production (`NUXT_PUBLIC_API_BASE`). Хостинг фронта — Vercel.

## Ветки

| Ветка | Назначение |
|-------|------------|
| `main` | Стабильная сборка / релизы |
| `front` | Nuxt frontend |
| `back` | Backend API (локальные stubs; полный контракт уже на prod) |
| `docs` | Документация-контракт |

Рабочий процесс: фичи в `front` / `back`, контракты сначала или параллельно в `docs`. Перед задачей: `git fetch && git pull`, прочитать новые коммиты других участников и обновить `docs/` под фактическое состояние. После задачи: один Google-style коммит на задачу и пуш в [souler777/hackaton](https://github.com/souler777/hackaton).

## Стек

- **Frontend:** Nuxt 4, Vue 3, Pinia, PWA
- **Backend:** FastAPI (Python); prod — Postgres; локально допустимы stubs / SQLite
- **AI:** Infron (OpenAI-compatible), только с backend (`INFRON_*` в env бэка)
- **Контракт API:** OpenAPI 3 — `docs/openapi.yaml` (= живой хост)

## Быстрый старт

```bash
# Frontend → prod API
git checkout front
cd frontend
cp .env.example .env   # NUXT_PUBLIC_API_BASE=https://www.dartyr.fun/sintez/api/v1
npm i && npm run dev

# Backend (локальные stubs; опционально)
git checkout back
cd backend
cp .env.example .env
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
# Swagger: http://localhost:8000/docs
```

## Документация

1. [docs/product.md](docs/product.md) — продукт, правила ключа, монетизация, AI
2. [docs/architecture.md](docs/architecture.md) — структура репо, env, ownership
3. [docs/domain.md](docs/domain.md) — роли, сущности, статусы, happy-path
4. [docs/api.md](docs/api.md) — REST-контракт (человекочитаемый)
5. [docs/openapi.yaml](docs/openapi.yaml) — OpenAPI 3 (зеркало prod)
6. [docs/integration.md](docs/integration.md) — стык фронт ↔ бэк
7. [docs/frontend-phases.md](docs/frontend-phases.md) — фазы фронта и ownership
8. Чекпоинты: [docs/checkpoints/](docs/checkpoints/)

## Статус склейки (актуально)

| Зона | Состояние |
|------|-----------|
| Prod API | Полный контракт (auth, tasks, freeze, role-swaps, pilots, keys, AI, …) |
| Frontend auth / onboarding / tasks | Живой API через `composables/useApi.ts` |
| Frontend pilots / keys / orders / AI-подписка | Пока `mocks/` + fallback |
| Local `backend/` | In-memory stubs, без AI/role-swap/freeze |
| Модерация (демо AI+support, чат risk≥60%) | Контракт в docs; админка / API — следующий трек |

## Коммиты

- `feat(customer):` / `feat(developer):` / `feat(api):`
- `chore(frontend):` / `chore(backend):`
- `docs:`
