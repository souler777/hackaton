# REST API v1

Base: `/api/v1`  
Auth: `Authorization: Bearer <access_token>` (JWT)  
Content-Type: `application/json`  
Ошибки: `{ "detail": string | object, "code"?: string }`  
Машиночитаемый контракт: [openapi.yaml](./openapi.yaml) → Swagger UI бэка `/docs`.

## Auth

| Method | Path | Body / notes | Response |
|--------|------|--------------|----------|
| POST | `/auth/register` | `{ email, password, displayName }` | `{ user, accessToken, refreshToken }` |
| POST | `/auth/login` | `{ email, password }` | то же |
| POST | `/auth/refresh` | `{ refreshToken }` | `{ accessToken, refreshToken }` |
| GET | `/auth/me` | — | `User` |
| PATCH | `/auth/me/onboarding` | `{ role, workFormat, companyVerified? }` | `User` |

## Tasks (entrepreneur)

| Method | Path | Notes | Response |
|--------|------|-------|----------|
| GET | `/tasks` | свои задачи | `Task[]` |
| POST | `/tasks` | создать draft | `Task` |
| GET | `/tasks/{id}` | — | `Task` |
| PATCH | `/tasks/{id}` | поля roadmap | `Task` |
| POST | `/tasks/{id}/ai-review` | мок/LLM замечания | `{ aiFlags, unrealistic, hints[] }` |
| POST | `/tasks/{id}/publish` | блок если unrealistic (или warn+force) | `Task` |
| POST | `/tasks/upload` | `multipart` файл ТЗ → draft | `Task` |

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

## Matching

| Method | Path | Notes | Response |
|--------|------|-------|----------|
| GET | `/tasks/{id}/matches` | для entrepreneur | `{ developerId, matchPercent, rationale, categories[] }[]` |
| GET | `/orders` | лента для developer | `OrderCard[]` |

`OrderCard.access` считается на бэке с учётом активных ключей.

## Pilots

| Method | Path | Notes | Response |
|--------|------|-------|----------|
| POST | `/pilots` | `{ taskId, developerId, kpi?, mentorId? }` | `Pilot` |
| GET | `/pilots` | `?role=entrepreneur\|developer` | `Pilot[]` |
| GET | `/pilots/{id}` | — | `Pilot` |
| POST | `/pilots/{id}/submit` | → `awaiting_confirm` | `Pilot` |
| POST | `/pilots/{id}/confirm` | entrepreneur; **выдаёт Key** | `{ pilot, key }` |
| POST | `/pilots/{id}/fail` | revoke ключа если был / статус failed | `Pilot` |

## Keys

| Method | Path | Notes | Response |
|--------|------|-------|----------|
| GET | `/keys` | `?mine=1` или все активные (admin) | `Key[]` |
| GET | `/keys/me` | активные ключи текущего developer | `Key[]` |
| GET | `/keys/by-pain` | `?painId=&industry=` | `Key \| null` |
| POST | `/keys/{id}/revoke` | вручную / по правилам | `Key` |

Правило выдачи при `confirm`: если на `(painId, industry)` уже есть активный ключ у другого — 409 `{ code: "pain_locked" }` (или политика overwrite — зафиксировать в PR; default: не перезаписывать без revoke).

## Notifications (минимум)

| Method | Path | Response |
|--------|------|----------|
| GET | `/notifications` | `{ id, type, text, read, createdAt }[]` |
| POST | `/notifications/{id}/read` | 204 |

## CORS / фронт

Разрешить `http://localhost:3000`.  
Фронт: `$fetch(`${apiBase}/...`, { headers: { Authorization: `Bearer ${token}` } })`.

Пока бэк не готов — stores читают `frontend/mocks/*` с теми же shape, что в OpenAPI.
