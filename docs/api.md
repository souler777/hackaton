# REST API v1

**Production base:** `https://www.dartyr.fun/sintez/api/v1`  
**Local base:** `http://localhost:8000/api/v1`  
**Swagger:** https://www.dartyr.fun/sintez/docs  
**OpenAPI:** [openapi.yaml](./openapi.yaml) ↔ https://www.dartyr.fun/sintez/openapi.json  

Auth: `Authorization: Bearer <access_token>` (JWT)  
Content-Type: `application/json`  
Ошибки: `{ "detail": string | object, "code"?: string }`  
Health (вне `/api/v1`): `GET /health` → `{ "status": "ok", "ai": "infron"|"mock" }`

## Auth

| Method | Path | Body / notes | Response |
|--------|------|--------------|----------|
| POST | `/auth/register` | `{ email, password, displayName? }` | `{ user, accessToken, refreshToken }` |
| POST | `/auth/login` | `{ email, password }` | то же |
| POST | `/auth/refresh` | `{ refreshToken }` | `{ accessToken, refreshToken }` |
| GET | `/auth/me` | — | `User` |
| PATCH | `/auth/me/onboarding` | `{ role, workFormat, companyVerified? }` | `User` |

## Tasks (entrepreneur)

| Method | Path | Notes | Response |
|--------|------|-------|----------|
| GET | `/tasks` | свои задачи | `Task[]` |
| POST | `/tasks` | создать draft (`TaskWrite`) | `Task` |
| GET | `/tasks/{id}` | — | `Task` |
| PATCH | `/tasks/{id}` | поля roadmap | `Task` |
| POST | `/tasks/{id}/ai-review` | Infron/мок | `{ aiFlags, unrealistic, hints[], qualityScore? }` |
| POST | `/tasks/{id}/publish` | `?force=` если unrealistic | `Task` |
| POST | `/tasks/{id}/freeze` | заморозка боли | `Task` (`frozen`) |
| POST | `/tasks/{id}/unfreeze` | снять заморозку | `Task` |
| POST | `/tasks/upload` | `multipart` файл ТЗ → draft | `Task` |

`Task.status`: `draft` \| `published` \| `matching` \| `in_pilot` \| `done` \| `frozen` \| `expired`

Пример create/patch body:

```json
{
  "title": "Авторазбор претензий",
  "industry": "ритейл",
  "pain": "долгий ручной разбор жалоб",
  "constraints": "1 неделя, без доступа к ПДн",
  "expectedResult": "черновик классификатора",
  "kpi": "accuracy >= 80% на 50 кейсах"
}
```

## Developers & proofs

| Method | Path | Notes | Response |
|--------|------|-------|----------|
| GET | `/developers/{id}` | публичный профиль | `DeveloperProfile` |
| GET | `/developers/me` | свой | `DeveloperProfile` |
| PATCH | `/developers/me` | name, company | `DeveloperProfile` |
| GET | `/developers/me/proofs` | — | `Proof[]` |
| POST | `/developers/me/proofs` | `{ kind, title, url?, note? }` | `Proof` |
| DELETE | `/developers/me/proofs/{id}` | — | 204 |
| POST | `/developers/me/expertise/recompute` | AI-вердикт по proofs | `ExpertiseCategory[]` |
| GET | `/developers/me/categories` | — | `ExpertiseCategory[]` |

## Matching & orders

| Method | Path | Notes | Response |
|--------|------|-------|----------|
| GET | `/tasks/{id}/matches` | для entrepreneur | match list |
| GET | `/orders` | лента для developer | `OrderCard[]` |

`OrderCard.access` считается на бэке с учётом активных ключей: `open` \| `exclusive-you` \| `locked-by-other`.

## Role-swaps (рокировка)

| Method | Path | Notes | Response |
|--------|------|-------|----------|
| POST | `/role-swaps` | старт перед пилотом | `RoleSwap` |
| GET | `/role-swaps/{id}` | — | `RoleSwap` |
| POST | `/role-swaps/{id}/submit` | ответы сторон | `RoleSwap` |

Пилот без прошедшей рокировки бэк может отвергнуть.

## Pilots

| Method | Path | Notes | Response |
|--------|------|-------|----------|
| POST | `/pilots` | `{ taskId, developerId, kpi?, mentorId? }` | `Pilot` |
| GET | `/pilots` | `?role=entrepreneur\|developer` | `Pilot[]` |
| GET | `/pilots/{id}` | — | `Pilot` |
| POST | `/pilots/{id}/submit` | → `awaiting_confirm` | `Pilot` |
| POST | `/pilots/{id}/confirm` | entrepreneur; **выдаёт Key** | `{ pilot, key }` |
| POST | `/pilots/{id}/fail` | failed / revoke ключа | `Pilot` |

## Keys

| Method | Path | Notes | Response |
|--------|------|-------|----------|
| GET | `/keys` | активные / фильтры | `Key[]` |
| GET | `/keys/me` | ключи текущего developer | `Key[]` |
| GET | `/keys/by-pain` | `?painId=&industry=` | `Key \| null` |
| POST | `/keys/{id}/touch` | активность по заказам (анти-AFK) | `Key` |
| POST | `/keys/{id}/revoke` | вручную / по правилам | `Key` |

Правила: TTL **14** дней; AFK ~**5** дней без touch → warn/revoke.  
При confirm: если на `(painId, industry)` уже активный ключ у другого — 409 `{ code: "pain_locked" }` (default: не перезаписывать).

## Notifications

| Method | Path | Response |
|--------|------|----------|
| GET | `/notifications` | `{ id, type, text, read, createdAt }[]` |
| POST | `/notifications/{id}/read` | 204 |

## AI (подписка = рутина; ключ модели только на бэке)

Все `POST /ai/*`, Bearer обязателен. Infron вызывается только сервером.

| Path | Назначение |
|------|------------|
| `/ai/task-rewrite` | черновик правок ТЗ |
| `/ai/chat/clarifying-questions` | пакет уточняющих вопросов |
| `/ai/demos/preflight` | AI-слой **до** модерации (не доставляет заказчику) |
| `/ai/demos/review` | % закрытия боли (после `approved` / для кабинета) |
| `/ai/similar-pilots` | похожие закрытые пилоты |
| `/ai/translate` | техязык ↔ язык бизнеса |
| `/ai/digest` | личный дайджест |
| `/ai/pilot-weekly` | недельная сводка по пилоту |

## Demos (пилот)

| Method | Path | Notes | Response |
|--------|------|-------|----------|
| POST | `/pilots/{id}/demos` | создать/сдать демку → `pending_ai` | `DemoSubmission` |
| GET | `/pilots/{id}/demos` | свои / видимые (entrepreneur только `approved`) | `DemoSubmission[]` |
| GET | `/demos/{id}` | — | `DemoSubmission` |

После create бэк сам: AI preflight → `pending_moderation` + `ModerationCase(type=demo)`.

## Chat (без клиентского поллинга модерации)

| Method | Path | Notes | Response |
|--------|------|-------|----------|
| GET | `/pilots/{id}/chat` | тред + `riskFill` (riskFill клиенту можно скрывать/урезать) | `ChatThread` + messages |
| POST | `/pilots/{id}/chat/messages` | тело `{ text }` → сервер сканит риск | `ChatMessage` + optional `escalated` |

На `POST .../messages` бэкенд:
1. сохраняет сообщение;
2. словарь/паттерны → обновляет `riskFill`;
3. если `riskFill ≥ 60` или critical → создаёт/обновляет `ModerationCase(type=chat)`;
4. **не** требует периодических запросов с фронта.

Опционально: WS/SSE только для доставки сообщений UI, не для «чека модерации».

## Admin / moderation (роль `support` \| `moderator`)

| Method | Path | Notes | Response |
|--------|------|-------|----------|
| GET | `/admin/moderation/cases` | `?type=demo\|chat&status=queued` | `ModerationCase[]` |
| GET | `/admin/moderation/cases/{id}` | кейс + payload (демо или окно чата) | `ModerationCaseDetail` |
| POST | `/admin/moderation/cases/{id}/claim` | взять в работу | `ModerationCase` |
| POST | `/admin/moderation/cases/{id}/decide` | `{ action, note? }` | `ModerationCase` |

`action` для demo: `approve` \| `reject` \| `request_changes`  
`action` для chat: `dismiss` \| `warn` \| `restrict` \| `resolve` (политика продукта)

Конфиг порога (env/бэк): `CHAT_RISK_ESCALATE_PCT=60` (default).

## CORS / фронт

Prod CORS уже пускает `http://localhost:3000` (credentials).  
Фронт: `composables/useApi.ts` + `NUXT_PUBLIC_API_BASE`.  
Подключено к API: auth, onboarding, tasks (list/create/patch/ai-review/publish).  
Остальное — `mocks/` с тем же shape, что OpenAPI, до подключения.
