# hackaton — Код внедрения

Публичный репозиторий: https://github.com/souler777/hackaton

Платформа: предприниматель формулирует боль и KPI → матчинг разработчиков → пилот → подтверждение KPI → **ключ на боль** (30 дней exclusive).

## Ветки

| Ветка | Назначение |
|-------|------------|
| `main` | Стабильная сборка / релизы |
| `front` | Nuxt frontend |
| `back` | Backend API |
| `docs` | Документация-контракт (источник правды для фронта и бэка) |

Рабочий процесс: фичи в `front` / `back`, контракты сначала или параллельно в `docs`. Перед задачей: `git fetch && git pull`.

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

Всё нужное для связки сторон — в `docs/` (4 файла):

1. [docs/architecture.md](docs/architecture.md) — структура репо, ветки, владение папками, сущности
2. [docs/domain.md](docs/domain.md) — роли, сценарии, ключ на боль, статусы
3. [docs/api.md](docs/api.md) — REST-контракт, ошибки, auth
4. [docs/openapi.yaml](docs/openapi.yaml) — OpenAPI 3 (Swagger)

## Коммиты

Google-style prefixes:

- `feat(customer):` / `feat(developer):` / `feat(api):`
- `chore(frontend):` / `chore(backend):`
- `docs:`

## Права

Репозиторий публичный. Коллабораторам нужна роль **admin** (или write как минимум) для пуша в ветки. Настройки: Settings → Collaborators.
