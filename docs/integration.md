# Как фронт и бэк стыкуются (чтобы не разъехалось)

Читать вместе с [api.md](./api.md), [openapi.yaml](./openapi.yaml), [domain.md](./domain.md).

## Главное правило

1. Сначала меняем **контракт** (`openapi.yaml` + `api.md` + при необходимости `domain.md`).
2. Потом `frontend/types/models.ts` — те же поля.
3. Потом бэк (Pydantic) и/или фронт (stores/mocks).
4. Не придумывать поля «только у себя» в обход OpenAPI.

Пока бэка нет — фронт живёт на `mocks/*`, но **shape как в API**.

## Кто что делает

| Действие | Кто инициирует (UI) | Где правда (сервер) |
|----------|---------------------|---------------------|
| Создать/править ТЗ, publish | Customer | `POST/PATCH /tasks`, `POST .../publish` |
| AI-вердикт ТЗ | Customer | `POST /tasks/{id}/ai-review` (бэк → Infron/мок) |
| Заморозка / жизнь задачи | Customer (+подписка UX) | `POST /tasks/{id}/freeze`, expiry считает бэк |
| Список matches | Customer | `GET /tasks/{id}/matches` |
| Лента заказов + access | Dev | `GET /orders` (access считает бэк по ключам) |
| Рокировка | обе роли | `POST /role-swaps`, `POST .../submit` |
| Старт пилота | после рокировки `passed` | `POST /pilots` (бэк отвергает без рокировки) |
| Confirm KPI → ключ | Customer | `POST /pilots/{id}/confirm` → **только бэк** выдаёт Key |
| AFK по ключу | система / Dev touch | `POST /keys/{id}/touch`, revoke/warn на бэке |
| AI-ассистенты подписки | UI кнопки | `POST /ai/*` на бэке, ключ Infron только там |

**Важно:** фронт Customer **не пишет** ключ в store «от себя». После confirm берёт `{ pilot, key }` из ответа API (на моке — один общий `grantFromPilot` в `stores/keys`, который потом заменяется ответом API).

## Что нельзя ломать

- `painId` + `industry` — ключ и lock заказов.
- `OrderCard.access` — только бэк (`open` / `exclusive-you` / `locked-by-other`).
- Ключ: TTL **14** дней, не продаётся, AFK ~**5** дней.
- AI-ключ модели — только env бэка, не `NUXT_PUBLIC_*`.

## Ownership файлов (антиконфликт)

| Зона | Кто трогает |
|------|-------------|
| `pages/entrepreneur/**`, `stores/tasks`, `mocks/tasks`, `mocks/ai`, `mocks/match` | Customer |
| `pages/developer/**`, `pages/developers/**`, `stores/developer`, `stores/keys`, `mocks/keys|orders|…` | Dev |
| `layouts/`, `components/ui/`, `types/models.ts` | только по договорённости + после правки OpenAPI |
| `docs/*` | сначала контракт, потом код |

Стык пилот→ключ: Customer жмёт confirm → Dev-экраны ключей/заказов читают то же состояние ключей (API или общий store-контракт).

## Env, которые должны совпасть

```bash
# front
NUXT_PUBLIC_API_BASE=http://localhost:8000/api/v1

# back
CORS_ORIGINS=http://localhost:3000
AI_PROVIDER=mock|infron
INFRON_API_KEY=...
INFRON_BASE_URL=https://api.infron.ai/v1
KEY_TTL_DAYS=14
KEY_AFK_DAYS=5
```

## Чеклист перед фичей

- [ ] Поле/эндпоинт есть в `openapi.yaml`?
- [ ] Строка есть в `api.md`?
- [ ] Тип есть в `frontend/types/models.ts`?
- [ ] Мок и store используют те же имена полей?
- [ ] Бэк валидирует тем же именем?
- [ ] Не полезли в чужую папку ownership?

Если хоть один пункт «нет» — сначала доки, потом код.
