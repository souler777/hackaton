# hackaton — Код внедрения

Публичный репозиторий: https://github.com/souler777/hackaton.

Платформа: предприниматель формулирует боль и KPI → матчинг разработчиков → пилот → подтверждение KPI → **ключ на боль** (30 дней exclusive).

## Ветки

| Ветка | Назначение |
|-------|------------|
| `main` | Стабильная сборка / релизы |
| `front` | Nuxt frontend |
| `back` | Backend API |
| `docs` | Документация-контракт (источник правды для фронта и бэка) |

Рабочий процесс: фичи в `front` / `back`, контракты сначала или параллельно в `docs`. Перед задачей: `git fetch && git pull`, прочитать новые коммиты других участников и обновить `docs/` под фактическое состояние. После задачи: один Google-style коммит на задачу и пуш в [souler777/hackaton](https://github.com/souler777/hackaton).

## Стек

- **Frontend:** Nuxt 3/4, Vue 3, Pinia, CSS variables
- **Backend:** FastAPI (Python), PostgreSQL
- **AI:** GigaChat / YandexGPT (или мок на прототипе)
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

1. [docs/architecture.md](docs/architecture.md) — структура репо, ветки, владение, env
2. [docs/domain.md](docs/domain.md) — роли, сценарии, ключ на боль, статусы
3. [docs/api.md](docs/api.md) — REST-контракт
4. [docs/openapi.yaml](docs/openapi.yaml) — OpenAPI 3 (Swagger)
5. [docs/frontend-phases.md](docs/frontend-phases.md) — **фазы фронта 0 / 1A / 1B / 2 / 3 и ownership папок**

Фронтендерам начинать с `docs/frontend-phases.md` + ветка `front`.

## Коммиты

Google-style prefixes:

- `feat(customer):` / `feat(developer):` / `feat(api):`
- `chore(frontend):` / `chore(backend):`
- `docs:`

## Права

Репозиторий публичный. Коллабораторам нужна роль **admin** (или write как минимум) для пуша в ветки. Настройки: Settings → Collaborators.
