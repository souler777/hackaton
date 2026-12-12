# Домен и сценарии

Продуктовые правила подробно: [product.md](./product.md).

## Роли

| Роль API | UI |
|----------|-----|
| `entrepreneur` | Кабинет заказчика |
| `developer` | Кабинет исполнителя |
| `support` / `moderator` | Админка модерации |

Формат работы: `solo` \| `company`. Для `company` — флаг `companyVerified` (мок Госуслуг на прототипе).

## Сущности

### User
`id`, `email`, `role`, `workFormat`, `companyVerified`, `displayName`

### Task (задача / ТЗ)
`id`, `title`, `industry`, `pain`, `constraints`, `expectedResult`, `kpi`, `status`, `aiFlags[]`, `unrealistic?`, `entrepreneurId`, `painId?`

**status:** `draft` → `published` → `matching` → `in_pilot` → `done`  
Также: `frozen` (заморозка боли), `expired` (таймер смысла / тишина).

Roadmap: проблема → боли → ограничения → результат → **KPI**.  
AI на шагах может выставить `unrealistic: true`.

### DeveloperProfile
`id`, `userId`, `name`, `company?`, `categories[]`, `proofIds[]`, `activeKeyIds[]`

### Proof
`id`, `developerId`, `kind` (`project`\|`certificate`\|`repo`), `title`, `url?`, `note?`

### ExpertiseCategory
`id`, `name`, `score` (0–100), `verdict` (`expert`\|`partial`\|`weak`), `evidenceIds[]`, `aiRationale`

### Match / OrderCard
`id`, `taskId`, `title`, `pain`, `industry`, `budget`, `deadline`, `matchPercent`, `access`, `keyHolderId?`

**access:**
- `open` — можно брать
- `exclusive-you` — у тебя ключ на эту боль
- `locked-by-other` — ключ у другого

### RoleSwap
Проверка взаимопонимания до пилота: заказчик отвечает «как исполнитель», разработчик — «как бизнес». Без `passed` в пилот не пускаем.

### Pilot
`id`, `taskId`, `developerId`, `kpi`, `status`, `mentorId?`

**status:** `active` → `awaiting_confirm` → `confirmed` \| `failed`

### DemoSubmission (демка в пилоте)
`id`, `pilotId`, `authorDeveloperId`, `demoText?`, `demoUrl?`, `status`, `aiVerdict?`, `moderatorId?`, `moderatorNote?`, `createdAt`, `decidedAt?`

**status:** `draft` → `pending_ai` → `pending_moderation` → `approved` \| `rejected` \| `changes_requested`

Предприниматель видит демо **только** после `approved`.

### ChatThread / ChatMessage
Тред привязан к `pilotId` (или `taskId`).  
На треде: `riskFill` (0–100), `moderationStatus` (`clear` \| `watching` \| `queued` \| `under_review` \| `resolved`).

Сообщение создаётся через API; бэкенд на `message.created`:
1. скан рискованных слов → прирост `riskFill` / critical;
2. при `riskFill ≥ 60` или critical → `ModerationCase`.

Поллинга с клиента нет.

### ModerationCase (очередь админки)
`id`, `type` (`demo` \| `chat`), `refId` (demoId или threadId), `pilotId`, `status`, `riskFill?`, `aiSummary?`, `priority`, `assigneeId?`, `createdAt`, `resolvedAt?`

**status:** `queued` → `in_progress` → `resolved` \| `dismissed`

Действия: `approve` \| `reject` \| `request_changes` \| `note` (для chat — warn/mute/close по политике).

### Key (киллерфича)
`id`, `painId`, `painLabel`, `industry`, `holderDeveloperId`, `grantedAt`, `expiresAt`, `daysLeft`, `confirmedEffect`, `revoked?`, `lastOrderTouchAt?`

Правила:
- одна активная боль (`painId` + `industry`) = один ключ;
- срок **14** дней (не 30);
- **нельзя** купить / продать / передать;
- ~**5** дней без `touch` по заказам ключа → предупреждение / revoke;
- похожие заказы только держателю (`exclusive-you` / `locked-by-other`).

## Сквозной happy-path

1. Entrepreneur: register → role → format → (gosuslugi) → Task → AI-review → publish.
2. Backend: matching; developer видит `/orders` с `access`.
3. Role-swap → `passed` → Pilot.
4. Developer сдаёт демку → AI preflight → **модерация support** → entrepreneur видит демо.
5. Чат: события сообщений → словарь риска → при ≥60% или critical → очередь модерации.
6. Entrepreneur `confirm` → Key на **14** дней; остальные по боли — `locked-by-other`.

## Что не в scope сейчас

Микрообучение / «университет», полноценный escrow, продажа ключей, junior+mentor как отдельный модуль (позже поверх подтверждённых пилотов).
