# Как фронт и бэк стыкуются (чтобы не разъехалось)

Читать вместе с [api.md](./api.md), [openapi.yaml](./openapi.yaml), [domain.md](./domain.md), [product.md](./product.md).

## Хосты

| Среда | Base URL |
|-------|----------|
| **Production** | `https://www.dartyr.fun/sintez/api/v1` |
| Swagger | https://www.dartyr.fun/sintez/docs |
| Local stubs | `http://localhost:8000/api/v1` |

Фронт: `NUXT_PUBLIC_API_BASE` (default = production). Клиент: `frontend/composables/useApi.ts` (Bearer + refresh).

## Главное правило

1. Сначала меняем **контракт** (`openapi.yaml` + `api.md` + при необходимости domain/product).
2. Сверяем с живым `https://www.dartyr.fun/sintez/openapi.json`.
3. Потом `frontend/types/models.ts` — те же поля.
4. Потом бэк (Pydantic) и/или фронт (stores).
5. Не придумывать поля «только у себя» в обход OpenAPI.

Mocks допустимы как **fallback**, shape = API.

## Что уже склеено на фронте

| Зона | Статус |
|------|--------|
| register / login / refresh / me | API |
| onboarding (`PATCH /auth/me/onboarding`) | API |
| tasks list / create / patch / ai-review / publish | API (+ mock fallback без токена) |
| pilots / keys / orders / role-swaps / `/ai/*` | пока mocks → подключать через `useApi` |
| Local `backend/` stubs | неполный набор; для демо используем prod |

## Кто что делает

| Действие | Кто инициирует (UI) | Где правда (сервер) |
|----------|---------------------|---------------------|
| Создать/править ТЗ, publish | Customer | `POST/PATCH /tasks`, `POST .../publish` |
| AI-вердикт ТЗ | Customer | `POST /tasks/{id}/ai-review` (бэк → Infron) |
| Заморозка / жизнь задачи | Customer (+подписка UX) | `POST /tasks/{id}/freeze`, expiry считает бэк |
| Список matches | Customer | `GET /tasks/{id}/matches` |
| Лента заказов + access | Dev | `GET /orders` (access считает бэк по ключам) |
| Рокировка | обе роли | `POST /role-swaps`, `POST .../submit` |
| Старт пилота | после рокировки `passed` | `POST /pilots` |
| Confirm KPI → ключ | Customer | `POST /pilots/{id}/confirm` → **только бэк** выдаёт Key |
| AFK по ключу | система / Dev touch | `POST /keys/{id}/touch`, revoke/warn на бэке |
| Сдать демку | Dev | `POST /pilots/{id}/demos` → AI → очередь модерации |
| Одобрить демку | Support (админка) | `POST /admin/moderation/cases/{id}/decide` → entrepreneur видит |
| Сообщение в чат | обе роли | `POST .../chat/messages` → риск на бэке; при ≥60% кейс |
| Разбор чата ИИ | бэк / админка | только по флагу/кейсу, **без** секундного поллинга |
| AI-ассистенты подписки | UI кнопки | `POST /ai/*` на бэке, ключ Infron только там |

**Важно:** фронт Customer **не пишет** ключ в store «от себя». После confirm берёт `{ pilot, key }` из ответа API (на моке — `grantFromPilot` в `stores/keys`).

**Важно:** предприниматель **не** получает демку до `approve` модератора. Фронт Dev не зовёт Infron напрямую «чтобы быстрее» — только API.

## Что нельзя ломать

- `painId` + `industry` — ключ и lock заказов.
- `OrderCard.access` — только бэк (`open` / `exclusive-you` / `locked-by-other`).
- Ключ: TTL **14** дней, не продаётся, AFK ~**5** дней.
- AI-ключ модели — только env бэка, не `NUXT_PUBLIC_*`.
- Демо → заказчик только после модерации (AI + support).
- Чат-модерация — **event-driven** на бэке; запрещён клиентский poll «каждые N мс» ради AI/риска.
- Порог эскалации чата default **60%** (`CHAT_RISK_ESCALATE_PCT`).

## Ownership файлов (антиконфликт)

| Зона | Кто трогает |
|------|-------------|
| `pages/entrepreneur/**`, `stores/tasks`, `mocks/tasks`, `mocks/ai`, `mocks/match` | Customer |
| `composables/useApi.ts`, `stores/auth` | Customer (+ Dev читает auth) |
| `pages/developer/**`, `pages/developers/**`, `stores/developer`, `stores/keys`, mocks keys/orders/… | Dev |
| `pages/admin/**` (очередь модерации) | Support UI / отдельный владелец; не мешать customer/dev вертикалям |
| `layouts/`, `components/ui/`, `types/models.ts` | по договорённости + после OpenAPI |
| `docs/*` | сначала контракт, потом код |

## Env, которые должны совпасть

```bash
# front
NUXT_PUBLIC_API_BASE=https://www.dartyr.fun/sintez/api/v1

# back
CORS_ORIGINS=http://localhost:3000,<vercel-origin>
ROOT_PATH=/sintez          # только на prod за nginx
AI_PROVIDER=infron
INFRON_API_KEY=...
INFRON_BASE_URL=https://api.infron.ai/v1
KEY_TTL_DAYS=14
KEY_AFK_DAYS=5
CHAT_RISK_ESCALATE_PCT=60
```

## Чеклист перед фичей

- [ ] Поле/эндпоинт есть в `openapi.yaml`?
- [ ] Есть в живом `/sintez/openapi.json` (или запланирован деплой)?
- [ ] Строка есть в `api.md`?
- [ ] Тип есть в `frontend/types/models.ts`?
- [ ] Store / mock используют те же имена полей?
- [ ] Бэк валидирует тем же именем?
- [ ] Не полезли в чужую папку ownership?

Если хоть один пункт «нет» — сначала доки, потом код.
