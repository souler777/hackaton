# REST API v1

Base: `/api/v1`  
Auth: `Authorization: Bearer <access_token>` (JWT)  
Content-Type: `application/json`  
Ошибки: `{ "detail": string | object, "code"?: string }`  
Машиночитаемый контракт: [openapi.yaml](./openapi.yaml) → Swagger UI бэка `/docs`.  
Стык фронт↔бэк без конфликтов: [integration.md](./integration.md).

Константы продукта (бэк): `KEY_TTL_DAYS=14`, `KEY_AFK_DAYS=5`.

## Auth

| Method | Path | Body / notes | Response |
|--------|------|--------------|----------|
| POST | `/auth/register` | `{ email, password, displayName }` | `{ user, accessToken, refreshToken }` |
| POST | `/auth/login` | `{ email, password }` | то же |
| POST | `/auth/refresh` | `{ refreshToken }` | `{ accessToken, refreshToken }` |
| GET | `/auth/me` | — | `User` |
| PATCH | `/auth/me/onboarding` | `{ role, workFormat, companyVerified? }` | `User` |

## Tasks (entrepreneur)

Roadmap-поля: `title`, `industry`, `pain`, `constraints`, `expectedResult` (условия пилота), `kpi`.

| Method | Path | Notes | Response |
|--------|------|-------|----------|
| GET | `/tasks` | свои задачи | `Task[]` |
| POST | `/tasks` | создать draft | `Task` |
| GET | `/tasks/{id}` | — | `Task` |
| PATCH | `/tasks/{id}` | поля roadmap; `editCount++` | `Task` |
| POST | `/tasks/{id}/ai-review` | Infron/мок | `{ aiFlags, unrealistic, hints[], qualityScore? }` |
| POST | `/tasks/{id}/publish` | блок если unrealistic без `force` | `Task` |
| POST | `/tasks/{id}/freeze` | заморозка боли `{ reason? }` | `Task` |
| POST | `/tasks/{id}/unfreeze` | снять паузу | `Task` |
| POST | `/tasks/upload` | `multipart` файл ТЗ → draft | `Task` |

Доп. поля `Task` (бэк считает / хранит): `painId`, `publishedAt`, `expiresAt`, `editCount`, `frozen`, `frozenReason`, `lastQuestionAt`, `lastAnswerAt`.  
Статусы: `draft` \| `published` \| `matching` \| `in_pilot` \| `done` \| `frozen` \| `expired`.

Тишина: если по задаче есть открытый вопрос исполнителя и долго нет ответа — бэк ускоряет expiry (право на тишину).

## Developers & proofs

| Method | Path | Notes | Response |
|--------|------|-------|----------|
| GET | `/developers/{id}` | публичный профиль | `DeveloperProfile` |
| GET | `/developers/me` | свой | `DeveloperProfile` |
| PATCH | `/developers/me` | name, company | `DeveloperProfile` |
| GET | `/developers/me/proofs` | — | `Proof[]` |
| POST | `/developers/me/proofs` | `{ kind, title, url?, note? }` | `Proof` |
| DELETE | `/developers/me/proofs/{id}` | — | 204 |
| POST | `/developers/me/expertise/recompute` | AI по proofs | `ExpertiseCategory[]` |
| GET | `/developers/me/categories` | — | `ExpertiseCategory[]` |

## Matching

| Method | Path | Notes | Response |
|--------|------|-------|----------|
| GET | `/tasks/{id}/matches` | entrepreneur; evidence-based | `MatchItem[]` |
| GET | `/orders` | лента developer | `OrderCard[]` |

`OrderCard.access` **только на бэке**: `open` \| `exclusive-you` \| `locked-by-other`.

## Role-swap (рокировка до пилота)

| Method | Path | Notes | Response |
|--------|------|-------|----------|
| POST | `/role-swaps` | `{ taskId, developerId }` | `RoleSwap` |
| GET | `/role-swaps/{id}` | — | `RoleSwap` |
| POST | `/role-swaps/{id}/submit` | `{ asRole, answers[] }` текущий юзер | `RoleSwap` |

`RoleSwap.status`: `pending` → `passed` \| `failed`.  
`POST /pilots` без `passed` рокировки → **409** `{ code: "role_swap_required" }`.

## Pilots

| Method | Path | Notes | Response |
|--------|------|-------|----------|
| POST | `/pilots` | `{ taskId, developerId, kpi?, mentorId?, roleSwapId }` | `Pilot` |
| GET | `/pilots` | `?role=entrepreneur\|developer` | `Pilot[]` |
| GET | `/pilots/{id}` | — | `Pilot` |
| POST | `/pilots/{id}/submit` | → `awaiting_confirm` | `Pilot` |
| POST | `/pilots/{id}/confirm` | entrepreneur; **выдаёт Key на 14 дней** | `{ pilot, key? }` |
| POST | `/pilots/{id}/fail` | failed; ключ не выдаём / revoke если был | `Pilot` |

При confirm: если на `(painId, industry)` уже чужой активный ключ → **409** `{ code: "pain_locked" }`.  
Если условия ключа не выполнены — `key` может быть `null`, пилот всё равно `confirmed`.

## Keys

| Method | Path | Notes | Response |
|--------|------|-------|----------|
| GET | `/keys` | фильтры по политике | `Key[]` |
| GET | `/keys/me` | активные ключи developer | `Key[]` |
| GET | `/keys/by-pain` | `?painId=&industry=` | `Key \| null` |
| POST | `/keys/{id}/touch` | developer открыл/принял заказ по ключу | `Key` |
| POST | `/keys/{id}/revoke` | вручную / AFK / expiry | `Key` |

AFK: нет `touch` ~5 дней по эксклюзивным заказам → notification warn → revoke.

Поля `Key`: + `lastOrderTouchAt?`, `revoked?`. TTL = 14 дней от `grantedAt`.

## AI-ассистенты (подписка / рутина)

Все вызовы **только через бэк** (Infron/мок). Не дают буст в выдаче и не выдают ключ.

| Method | Path | Кто | Body (кратко) | Response |
|--------|------|-----|---------------|----------|
| POST | `/ai/demos/review` | entrepreneur | `{ pilotId, demoText или demoUrl }` | `{ coveragePercent, strengths[], gaps[], summary }` |
| POST | `/ai/chat/clarifying-questions` | developer | `{ taskId }` | `{ questions[] }` |
| POST | `/ai/demos/preflight` | developer | `{ taskId, demoText }` | `{ coveragePercent, gaps[], summary }` |
| POST | `/ai/translate` | developer | `{ text, direction: tech_to_business\|business_to_tech }` | `{ text }` |
| POST | `/ai/similar-pilots` | developer | `{ taskId }` | `{ items[] }` |
| POST | `/ai/digest` | developer | — | `{ items[] }` |
| POST | `/ai/task-rewrite` | entrepreneur | `{ taskId }` | `{ suggestions[] }` |
| POST | `/ai/pilot-weekly` | entrepreneur | `{ pilotId }` | `{ summary, askNext[] }` |

На прототипе без подписки можно отдавать 402/403 `{ code: "subscription_required" }` или урезанный мок.

## Notifications

| Method | Path | Response |
|--------|------|----------|
| GET | `/notifications` | `{ id, type, text, read, createdAt }[]` |
| POST | `/notifications/{id}/read` | 204 |

Типы (ориентир): `task_expiring`, `silence_warning`, `key_afk_warning`, `key_revoked`, `pilot_awaiting_confirm`, `role_swap_pending`.

## CORS / фронт

Разрешить `http://localhost:3000`.  
Фронт: `$fetch(\`${apiBase}/...\`, { headers: { Authorization: \`Bearer ${token}\` } })`.

Пока бэк не готов — stores читают `frontend/mocks/*` с теми же shape, что в OpenAPI.
