# Синтез (hackaton)

Публичный репозиторий: https://github.com/souler777/hackaton.

Платформа: предприниматель формулирует боль и KPI → AI-проверка ТЗ → матчинг по подтверждённым результатам → рокировка → пилот → confirm KPI → **ключ на боль** (14 дней, нельзя купить/передать).

Короткий продуктовый обзор: [docs/product.md](./docs/product.md).

## Ветки

| Ветка | Назначение |
|-------|------------|
| `main` | Стабильная сборка / релизы |
| `front` | Nuxt frontend |
| `back` | Backend API |
| `docs` | Документация-контракт + продукт |

Рабочий процесс: фичи в `front` / `back`, контракты и продукт в `docs`. Перед задачей: `git fetch && git pull`, прочитать новые коммиты других участников и обновить `docs/` под фактическое состояние. После задачи: один Google-style коммит на задачу и пуш в [souler777/hackaton](https://github.com/souler777/hackaton).

## Стек

- **Frontend:** Nuxt 4, Vue 3, Pinia
- **Backend:** FastAPI (Python), PostgreSQL
- **AI:** мок на прототипе → Infron (OpenAI-compatible), ключ только на бэке
- **Контракт API:** OpenAPI 3 — `docs/openapi.yaml`

## Быстрый старт

```bash
# Frontend
git checkout front
cd frontend && npm i && npm run dev

# Backend
git checkout back
cd backend && python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
# Swagger UI: http://localhost:8000/docs
```

Базовый URL API для фронта: `http://localhost:8000/api/v1`  
(переменная `NUXT_PUBLIC_API_BASE`).

## Документация

1. [docs/product.md](./docs/product.md) — **функционал, киллеры, монетизация, AI**
2. [docs/domain.md](./docs/domain.md) — роли, сущности, статусы, ключ, рокировка
3. [docs/architecture.md](./docs/architecture.md) — структура репо, стек, env
4. [docs/api.md](./docs/api.md) — REST-контракт
5. [docs/integration.md](./docs/integration.md) — **стык фронт↔бэк, антиконфликты**
6. [docs/openapi.yaml](./docs/openapi.yaml) — OpenAPI 3
7. [docs/frontend-phases.md](./docs/frontend-phases.md) — фазы фронта и ownership
8. [docs/checkpoints/](./docs/checkpoints/) — ворды к продуктовому и тех чек-поинту

Фронтендерам: `docs/frontend-phases.md` + ветка `front`.  
Бэкендерам: `docs/domain.md` + `docs/api.md` + ветка `back`.

## Главные правила продукта (шпаргалка)

- Roadmap ТЗ: проблема → боли → ограничения → KPI → условия  
- Confirm KPI = факт доверия  
- Ключ: 14 дней, не продаётся, AFK ~5 дней → предупреждение/отзыв  
- Подписка снимает рутину, не покупает силу на рынке  
- AI только через backend  

## Коммиты

- `feat(customer):` / `feat(developer):` / `feat(api):`
- `chore(frontend):` / `chore(backend):`
- `docs:`

## Права

Репозиторий публичный. Коллабораторам нужен **write** (или admin) для пуша.
