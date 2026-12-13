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
| POST | `/auth/magic-link` | `{ email, displayName? }` — письмо со ссылкой для регистрации/входа | `202 { sent, expiresInMinutes, devLink? }` |
| POST | `/auth/magic-link/verify` | `{ token }` из ссылки | `{ user, accessToken, refreshToken }` |
| POST | `/auth/refresh` | `{ refreshToken }` | `{ accessToken, refreshToken }` |
| GET | `/auth/me` | — | `User` |
| PATCH | `/auth/me` | `{ displayName?, companyName?, phone? }` — редактирование своего профиля, без смены роли и верификации | `User` |
| PATCH | `/auth/me/onboarding` | `{ role, workFormat?, companyVerified? }` — тип аккаунта можно сохранить отдельно | `User` |

Пароль — не короче 8 символов, с буквами и цифрами; распространённые пароли не принимаются (`422 validation_error`).

После 5 неверных паролей для одного email за 15 минут вход блокируется: `429 too_many_attempts`, в `detail` — `{ message, retryAfter }` (`retryAfter` — ожидание в секундах).

В `User` есть `developerId` — id профиля разработчика (`dev-…`), который ждут matches, chats и pilots, **не id пользователя**; для других ролей — `null`. Также возвращаются `companyName` и `phone`.

**Регистрация по magic link.** Пользователь вводит email → `POST /auth/magic-link` → письмо со ссылкой `MAGIC_LINK_URL?token=…` (15 минут, одноразовая, работает только последняя, до 5 писем в час) → страница фронта отправляет `POST /auth/magic-link/verify {token}` → токены. Новый email создаёт аккаунт без пароля с `role: null` → экран выбора типа аккаунта: разработчик или работодатель (`PATCH /auth/me/onboarding {role}`), затем формат работы. Существующий email просто входит. Без SMTP на сервере ссылка приходит в `devLink` (тестовый режим).

## Tasks (entrepreneur)

Roadmap-поля: `title`, `industry`, `pain`, `constraints`, `expectedResult` (условия пилота), `kpi`.

| Method | Path | Notes | Response |
|--------|------|-------|----------|
| GET | `/tasks` | свои задачи | `Task[]` |
| POST | `/tasks` | создать draft | `Task` |
| GET | `/tasks/{id}` | — | `Task` |
| PATCH | `/tasks/{id}` | поля roadmap и `budget`; `editCount++` | `Task` |
| POST | `/tasks/{id}/ai-review` | детерминированные серверные правила | `{ aiFlags, unrealistic, hints[], qualityScore?, scores? }` |
| POST | `/tasks/{id}/publish` | блок если unrealistic без `force` | `Task` |
| POST | `/tasks/{id}/freeze` | заморозка боли `{ reason? }` | `Task` |
| POST | `/tasks/{id}/unfreeze` | снять паузу | `Task` |
| POST | `/tasks/upload` | `multipart` файл ТЗ → draft | `Task` |

Доп. поля `Task` (бэк считает / хранит): `painId`, `publishedAt`, `expiresAt`, `editCount`, `frozen`, `frozenReason`, `lastQuestionAt`, `lastAnswerAt`, `budget` (цена в ₽, `null` — по договорённости), `publishedForced` (опубликована вопреки вердикту AI с `force=true`). `TaskWrite` принимает `budget` — целое число ₽ или `null`.  
Статусы: `draft` \| `published` \| `matching` \| `in_pilot` \| `done` \| `frozen` \| `expired`.

Вердикт AI-review, `aiFlags` и `qualityScore` считаются детерминированными серверными правилами. `scores` содержит части оценки 0..100: `completeness`, `result`, `conditions`, `pain`, `quality`.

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
| GET | `/developers/me/works` | все работы разработчика: в работе, на проверке, принятые и непринятые | `DeveloperWork[]` |
| GET | `/developers/{id}/works` | публично, только работы, принятые заказчиком | `DeveloperWork[]` |

`DeveloperWork`: `{ pilotId, taskTitle, industry, result, status, confirmedEffect, startedAt, closedAt, deliverables }`. `result` — цель работы, `closedAt` и `confirmedEffect` могут быть `null`, `deliverables` — количество сданных результатов.

## Matching

| Method | Path | Notes | Response |
|--------|------|-------|----------|
| GET | `/tasks/{id}/matches` | entrepreneur; evidence-based | `MatchItem[]` |
| GET | `/orders` | лента developer | `OrderCard[]` |

`OrderCard.access` **только на бэке**: `open` \| `exclusive-you` \| `locked-by-other`.  
Дополнительные поля `OrderCard`: `constraints`, `kpi`, `expectedResult`, `budgetRub`, `publishedForced`.

## Role-swap (legacy)

Рокировка заменена общением в чате: для запуска пилота она больше не нужна. Эндпоинты сохранены для совместимости.

| Method | Path | Notes | Response |
|--------|------|-------|----------|
| POST | `/role-swaps` | `{ taskId, developerId }` | `RoleSwap` |
| GET | `/role-swaps/{id}` | — | `RoleSwap` |
| POST | `/role-swaps/{id}/submit` | `{ asRole, answers[] }` текущий юзер | `RoleSwap` |

`RoleSwap.status`: `pending` → `passed` \| `failed`.

## Pilots

| Method | Path | Notes | Response |
|--------|------|-------|----------|
| POST | `/pilots` | `{ taskId, developerId, kpi?, mentorId?, roleSwapId? }`; `roleSwapId` — необязательный legacy-параметр | `Pilot` |
| GET | `/pilots` | `?role=entrepreneur\|developer` | `Pilot[]` |
| GET | `/pilots/{id}` | — | `Pilot` |
| POST | `/pilots/{id}/submit` | → `awaiting_confirm` | `Pilot` |
| POST | `/pilots/{id}/confirm` | entrepreneur; **выдаёт Key на 14 дней** и открывает чат | `{ pilot, key?, chatId }` |
| POST | `/pilots/{id}/fail` | failed; ключ не выдаём / revoke если был | `Pilot` |

При старте работы, отправке результата и отклонении пилота бэк добавляет системное сообщение в чат этой задачи и разработчика.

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
| POST | `/ai/task-rewrite` | entrepreneur | `{ taskId, fields? }` — suggestions только для перечисленных полей | `{ suggestions[] }` |
| POST | `/ai/pilot-weekly` | entrepreneur | `{ pilotId }` | `{ summary, askNext[] }` |
| POST | `/ai/transcribe` | любой авторизованный | `multipart`: `audio` — запись голоса webm, ogg, mp3, wav или m4a | `{ text }` |

В `fields` можно передать `title`, `industry`, `pain`, `constraints`, `kpi`, `expectedResult`. Предложения по переписыванию сохраняют числа и факты пользователя.

Транскрибация выполняется Whisper через Infron. Текст только возвращается, запись не сохраняется. Ошибки: `503 transcribe_unavailable`, `413 audio_too_large`, `400 audio_too_short`, `429 too_many_requests`, `502 transcribe_failed`.

На прототипе без подписки можно отдавать 402/403 `{ code: "subscription_required" }` или урезанный мок.

## Chats (заказчик ↔ разработчик)

Чат заменяет рокировку: стороны договариваются в нём. Понравился пилот → заказчик подтверждает KPI → `POST /pilots/{id}/confirm` открывает чат и возвращает `chatId`.
Открыть чат можно и раньше. Один чат на пару «задача + разработчик», доступ только у двоих.

| Method | Path | Кто | Notes | Response |
|--------|------|-----|-------|----------|
| POST | `/chats` | участник | `{ pilotId }` — entrepreneur; `{ taskId, developerId }` — entrepreneur пишет разработчику из подборки; `{ taskId }` — developer отвечает на открытый заказ. Новый чат → 201, существующий → 200; новый чат по неоткрытой задаче → 409 `task_not_open`; проваленный пилот → 409 `pilot_not_chattable` | `Chat` |
| GET | `/chats` | участник | мои чаты, свежие сверху, с `lastMessage` и `unreadCount` | `Chat[]` |
| GET | `/chats/{id}` | участник | — | `Chat` |
| GET | `/chats/{id}/messages` | участник | `?after=<id>&limit=50&markRead=true` — опрос новых | `ChatMessage[]` (старые сверху) |
| POST | `/chats/{id}/messages` | участник | `{ text }` 1–4000 символов; > 30 в минуту → 429 | `201 ChatMessage` |
| POST | `/chats/{id}/files` | участник | `multipart`: `file` и необязательная подпись `text` до 4000 символов; файл до `FILE_MAX_MB`, по умолчанию 50 МБ | `201 ChatMessage` |
| POST | `/chats/{id}/read` | участник | отметить прочитанным | 204 |

В `ChatMessage` добавлено необязательное вложение `file`: `{ id, name, size, mime, createdAt }`. Скачивание — `GET /files/{id}`.

В `Chat` также возвращаются `taskStatus` и `pilotStatus`. Первое сообщение — системное. Уведомления: `chat_opened` второй стороне (разработчику или заказчику); `chat_message` — одно на пачку непрочитанных.
Фронт опрашивает `GET /chats/{id}/messages?after=<последний id>` раз в 3–5 секунд и `GET /chats` для бейджа непрочитанных.

## Результаты работы и файлы

| Method | Path | Кто | Notes | Response |
|--------|------|-----|-------|----------|
| GET | `/pilots/{id}/deliverables` | участники пилота | результаты работы | `Deliverable[]` |
| POST | `/pilots/{id}/deliverables` | developer | `multipart`: файл `file` **или** ссылка `repoUrl`, необязательный `note` до 4000 символов; закрытый пилот → 409 `pilot_closed` | `201 Deliverable` |
| POST | `/deliverables/{id}/review` | участники пилота | запросить разбор результата AI | `Deliverable` |
| GET | `/files/{id}` | участники чата/работы | скачать вложение чата или файл результата; остальным → 403 `not_file_participant` | файл |

`Deliverable`: `{ id, pilotId, kind, url, file, note, reviewId, aiStatus, aiSummary, createdAt }`.  
`kind`: `repo` \| `file`; `url` — ссылка для репозитория; `file` — `{ id, name, size, mime, createdAt }` для файла. `aiStatus`: `none` \| `running` \| `done` \| `failed`; `reviewId` и `aiSummary` могут быть `null`.

Сданный результат также публикуется сообщением в чате задачи и разработчика. Если чата ещё нет, бэк создаёт его с системным сообщением.

Для публичного GitHub-репозитория или ZIP AI-разбор запускает приватное code review: в `Deliverable.reviewId` возвращается его id, отчёт доступен через `GET /code-reviews/{reviewId}`. Для документов PDF/DOCX/XLSX, текста и кода разбор возвращается в `aiSummary`: `{ summary, coveragePercent, strengths, gaps }` либо `{ error }`.

Файл всегда отдаётся как attachment с `X-Content-Type-Options: nosniff`: отправленные HTML или SVG не исполняются на origin бэка.

## Code review (проверка проектов разработчика)

| Method | Path | Кто | Notes | Response |
|--------|------|-----|-------|----------|
| POST | `/code-reviews` | developer | `{ githubUrl, consent: true, proofId? }` — публичный GitHub | `202 CodeReview` |
| POST | `/code-reviews/upload` | developer | multipart: `file` (ZIP), `consent`, `proofId?` | `202 CodeReview` |
| GET | `/code-reviews/{id}` | зависит от `purpose` | статус и прогресс, по готовности — полный отчёт | `CodeReview` |
| GET | `/developers/me/code-reviews` | developer | мои проверки профиля без тела отчёта | `CodeReview[]` |
| GET | `/developers/{id}/code-reviews` | все, без токена | готовые проверки профиля разработчика | `CodeReview[]` |

Статусы: `queued → fetching → analyzing → reviewing → done | failed`; фронт опрашивает `GET /code-reviews/{id}` и показывает `stage` и `progress`.

В `CodeReview` есть `purpose`: `profile` — подтверждение навыков, публичный отчёт; `deliverable` — проверка результата работы, с `pilotId`. Проверки результатов видны только двум участникам пилота, остальным возвращается 404 `code_review_not_found`; они не учитываются как доказательство навыков и не попадают в списки проверок профиля.

В отчёте результата работы есть оценка соответствия задаче `taskFit`. Каждый элемент `scores.dimensions` дополнительно содержит `verdict` — словесную оценку, и `explain` — список простых предложений, объясняющих балл по фактам проверки.

Отчёт проверки профиля публичный. Код только читается (не запускается); без `consent: true` → `400 consent_required`.
В очереди/работе может быть до 5 проверок разработчика, из них не больше 2 ZIP-загрузок; сверх лимита → `409 review_queue_full`. Тот же GitHub-репозиторий или архив с тем же именем, если проверка уже в очереди или готова, → `409 review_duplicate`. Повторный запуск провалившейся проверки заменяет её запись.
Модели: архитектура — Kimi, ревью файлов — DeepSeek, перепроверка находок — GLM (Infron); текст для бизнеса — GigaChat (`AI_PROVIDER=gigachat`).
Баллы считает сервер по фактам и подтверждённым находкам, не модель. Готовый отчёт проверки профиля добавляет доказательство в компетенции разработчика.
Ошибки при загрузке кода приходят в `errorCode`: `repo_not_found`, `ref_not_found`, `github_rate_limited`, `archive_too_large`, `bad_archive`, `no_source`, `interrupted`, `review_failed`.

## Notifications

| Method | Path | Response |
|--------|------|----------|
| GET | `/notifications` | `{ id, type, text, read, createdAt }[]` |
| POST | `/notifications/{id}/read` | 204 |

Типы (ориентир): `task_expiring`, `silence_warning`, `key_afk_warning`, `key_revoked`, `pilot_awaiting_confirm`, `role_swap_pending`.  
Бэк также шлёт: `task_expired`, `task_frozen`, `role_swap_result`, `pilot_started`, `pilot_confirmed`, `pilot_failed`, `key_granted`.

## Live updates

| Method | Path | Notes | Response |
|--------|------|-------|----------|
| GET | `/me/updates` | дешёвый снимок для опроса каждые несколько секунд | `{ signature, notificationsUnread, chatsUnread, lastNotification }` |

Если `signature` изменилась, фронт обновляет свои списки. `lastNotification` — текст последнего непрочитанного уведомления или `null`.

## Как это реализовано на бэке (ветка `back`)

- Принудительная публикация: `POST /tasks/{id}/publish?force=true`; без `force` нереалистичное ТЗ → `400 task_unrealistic`, в `detail` — `aiFlags` и `hints`.
- Ошибки валидации `422 validation_error`: `detail = { message, fields: [{ field, message }] }`; входные данные и внутренние детали валидатора не возвращаются.
- `GET /keys?mine=true` — все ключи текущего разработчика вместе с историей (revoked/expired); без `mine` — все активные ключи.
- Публичный `GET /developers/{id}` работает и без токена.

Коды ошибок (`code` в теле ответа):

| HTTP | code | Когда |
|------|------|-------|
| 400 | `task_unrealistic` | publish без `force` |
| 400 | `magic_link_invalid`, `magic_link_used`, `magic_link_expired` | ссылка из письма не подходит |
| 400 | `consent_required` | нет согласия на отправку кода на AI-анализ |
| 400 | `bad_repo_url` | ссылка на репозиторий имеет неверный формат |
| 400 | `bad_archive` | файл результата не является ZIP-архивом |
| 400 | `audio_too_short` | слишком короткая аудиозапись для транскрибации |
| 401 | `not_authenticated`, `invalid_token`, `invalid_credentials`, `invalid_refresh_token` | авторизация |
| 429 | `too_many_requests` | больше 5 писем в час на один email или превышен лимит транскрибаций |
| 429 | `too_many_attempts` | 5 неверных паролей для одного email за 15 минут |
| 502 / 503 | `email_send_failed` / `email_not_configured` | письмо не ушло / почта не настроена |
| 502 | `transcribe_failed` | ошибка транскрибации аудио |
| 503 | `transcribe_unavailable` | транскрибация временно недоступна |
| 403 | `role_required`, `not_task_owner`, `role_mismatch`, `not_key_holder`, `not_pilot_developer`, `not_pilot_participant`, `not_role_swap_participant`, `task_not_visible`, `not_file_participant` | чужая роль / объект / файл |
| 404 | `task_not_found`, `pilot_not_found`, `key_not_found`, `developer_not_found`, `proof_not_found`, `role_swap_not_found`, `notification_not_found`, `deliverable_not_found`, `file_not_found`, `code_review_not_found` | нет объекта или приватная проверка результата недоступна |
| 409 | `pain_locked` | чужой активный ключ на `(painId, industry)` |
| 409 | `email_taken`, `role_locked`, `task_locked`, `task_not_draft`, `task_not_open`, `task_not_frozen`, `task_not_freezable`, `pilot_not_active`, `pilot_not_awaiting_confirm`, `pilot_closed`, `role_swap_closed`, `key_inactive` | неверный статус |
| 409 | `review_duplicate`, `review_queue_full` | дубликат проекта / переполнена очередь проверок |
| 413 | `file_too_large` | upload > 2 МБ |
| 413 | `audio_too_large` | слишком большая аудиозапись |
| 422 | `validation_error` | тело запроса не по схеме |

Подробности и пробелы контракта: [backend/README.md](../backend/README.md).

## CORS / фронт

Разрешить `http://localhost:3000`.  
Фронт: `$fetch(\`${apiBase}/...\`, { headers: { Authorization: \`Bearer ${token}\` } })`.

Пока бэк не готов — stores читают `frontend/mocks/*` с теми же shape, что в OpenAPI.
