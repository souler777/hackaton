# Backend «Синтез»

FastAPI + async SQLAlchemy 2. Контракт: [`../docs/openapi.yaml`](../docs/openapi.yaml), [`../docs/api.md`](../docs/api.md), правила продукта: [`../docs/domain.md`](../docs/domain.md), [`../docs/product.md`](../docs/product.md).
Описание всех эндпоинтов и функций: [FUNCTIONS.md](./FUNCTIONS.md).
Соответствие контракту проверяет тест `tests/test_contract.py` (все пути и методы, коды ответов, поля, enum).

## Запуск

```bash
cd backend
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
cp .env.example .env               # по умолчанию SQLite + мок AI + демо-данные
uvicorn app.main:app --reload --port 8000
```

- Swagger: http://localhost:8000/docs, OpenAPI JSON: `/openapi.json`, health: `/health`
- Префикс API: `/api/v1`, фронт: `NUXT_PUBLIC_API_BASE=http://localhost:8000/api/v1`
- Тесты: `pytest` (≈1 мин, сквозной сценарий + правила + контракт)

**Postgres:** `DATABASE_URL=postgresql+asyncpg://user:pass@host:5432/hackaton`, затем `alembic upgrade head` и `AUTO_CREATE_TABLES=false`.
На SQLite таблицы создаются сами при старте. На Postgres прогон не делался — схема и миграция общие.

**AI:** `AI_PROVIDER=mock` (детерминированные правила) или `infron` + `INFRON_API_KEY`. Ключ модели только в env бэка.
При любой ошибке Infron ответ строится моком — AI не ломает сценарий.

## Демо-данные

При пустой БД и `SEED_DEMO=true`. Пароль у всех `demo1234`. ID совпадают с `frontend/mocks/*`.

| Email | Роль | Что показывает |
|-------|------|----------------|
| `demo@example.com` | предприниматель «Северная линия» | task-1..3; `pilot-1` ждёт confirm → ключ dev-3 |
| `owner@example.com` | предприниматель «Продукт и сервис» | задачи ленты заказов |
| `maxim@example.com` | dev-1 Максим Ветров | `key-claims` → заказ `task-claims` = `exclusive-you` |
| `anna@example.com` | dev-2 Анна Котова | `task-claims` и `task-churn` = `locked-by-other` |
| `ilya@example.com` | dev-3 Илья Орлов | `key-churn`, пилот `pilot-1` |

## Структура

```
app/
  main.py            create_app(): CORS, ошибки, роутеры, create_all + seed в lifespan
  core/              config (env), security (JWT, bcrypt), errors ({detail, code}), clock
  db/                engine/session (одна транзакция на запрос), Base, UTCDateTime
  models/            ORM-сущности
  schemas/models.py  Pydantic 1:1 с OpenAPI; convert.py — ORM → ответ
  services/          бизнес-правила: keys, tasks, matching, expertise, ai, notifications
  api/deps.py        текущий пользователь, роли, ленивые sweeps
  api/v1/            роутеры по тегам контракта
alembic/             миграции (0001 — начальная схема)
tests/               сквозные тесты, правила, контракт
```

## Правила, реализованные на сервере

**Ключ на боль** (`services/keys.py`)
- выдаётся только в `POST /pilots/{id}/confirm`; купить/передать нельзя (`touch`/`revoke` — только держатель);
- один активный ключ на `(painId, industry)` — проверка в коде + частичный уникальный индекс в БД;
- чужой активный ключ → `409 pain_locked`, пилот остаётся `awaiting_confirm`;
- `key: null`, если у этого же разработчика уже есть ключ на боль или KPI без числа (эффект не проверить);
- TTL 14 дней; нет `touch` 5 дней → уведомление `key_afk_warning`, ещё через 1 день → revoke;
- провал пилота держателя по той же боли → revoke; истечение → revoke (`key_revoked`).

**Доступ к заказам** — `OrderCard.access` считает только бэк: `exclusive-you` / `open` / `locked-by-other`.
Похожие боли в одной отрасли получают общий `painId` (сходство формулировок ≥ 0.5), поэтому ключ закрывает «похожие заказы».
Для задачи с чужим ключом `/tasks/{id}/matches` возвращает только держателя, а рокировка с другим → `409 pain_locked`.

**Рокировка → пилот:** `POST /pilots` без `passed`-рокировки → `409 role_swap_required`. Вердикт по обеим сторонам выносится, когда ответили оба (AI/мок: ответы по теме боли, у заказчика — чем мерить результат).

**Жизнь задачи** (`services/tasks.py`): `draft → published → matching (при первом подборе) → in_pilot → done`.
Таймер смысла 21 день (`expiresAt`), предупреждение за 3 дня, затем `expired` (можно опубликовать снова).
Заморозка ставит таймер на паузу; авто-заморозка после 8 правок опубликованной задачи. Право на тишину: вопрос без ответа 72 ч → срок −3 дня.
Правила применяются лениво перед чтением (`api/deps.py → run_sweeps`), отдельный планировщик не нужен.

**Матчинг** (`services/matching.py`) — по фактам: подтверждённые пилоты по похожей боли (до 40), в отрасли (до 15), компетенции, подтверждённые доказательствами (до 25), близкие кейсы (до 20).
Score компетенции считает сервер по числу доказательств и подтверждённых пилотов; AI только сопоставляет доказательства с категориями.

## Решения в рамках контракта (зафиксировать в docs при согласии)

- `POST /tasks/{id}/publish?force=true` — принудительная публикация; без `force` нереалистичное ТЗ → `400 task_unrealistic` с `aiFlags/hints`.
- `PATCH /auth/me/onboarding`: смена уже выбранной роли → `409 role_locked`; `companyVerified` учитывается только для `company`.
- `GET /keys?mine=true` — все мои ключи вместе с историей; без `mine` — карта активных ключей.
- `POST /role-swaps` повторно для той же пары возвращает открытую рокировку (`200`).
- Ответы `/ai/similar-pilots`, `/ai/digest`, `/ai/task-rewrite`, `/ai/pilot-weekly` — схемы описаны в Swagger (в контракте только `200`).
- Подписка на AI-ассистентов на прототипе не проверяется (`docs/api.md` это допускает).

## Пробелы контракта

- **Вопросы рокировки** — в `RoleSwap` нет поля `questions`; фронту сейчас нужно держать вопросы у себя.
- **Право на тишину** — нет эндпоинта вопрос/ответ по задаче, поэтому `lastQuestionAt/lastAnswerAt` пока никто не выставляет (логика готова).
- **Бюджет и срок** в `OrderCard` вычисляются из текста «Условий» (`expectedResult`) — отдельных полей в `Task` нет.
