# Домен и сценарии

## Роли

| Роль API | UI |
|----------|-----|
| `entrepreneur` | Кабинет заказчика |
| `developer` | Кабинет исполнителя |

Формат работы: `solo` | `company`. Для `company` — флаг `companyVerified` (мок Госуслуг).

## Сущности

### User
`id`, `email`, `role`, `workFormat`, `companyVerified`, `displayName`

### Task (задача / ТЗ)
`id`, `title`, `industry`, `pain`, `constraints`, `expectedResult`, `kpi`, `status`, `aiFlags[]`, `unrealistic?`, `entrepreneurId`

**status:** `draft` → `published` → `matching` → `in_pilot` → `done`

Roadmap создания: проблема → боли → ограничения → результат → **KPI**.  
На шагах AI возвращает подсказки; может выставить `unrealistic: true`.

### DeveloperProfile
`id`, `userId`, `name`, `company?`, `categories[]`, `proofIds[]`, `activeKeyIds[]`

### Proof
`id`, `developerId`, `kind` (`project`|`certificate`|`repo`), `title`, `url?`, `note?`

### ExpertiseCategory
`id`, `name`, `score` (0–100), `verdict` (`expert`|`partial`|`weak`), `evidenceIds[]`, `aiRationale`

### Match / OrderCard (вид для разработчика)
`id`, `taskId`, `title`, `pain`, `industry`, `budget`, `deadline`, `matchPercent`, `access`, `keyHolderId?`

**access:**
- `open` — можно брать
- `exclusive-you` — у тебя ключ на эту боль
- `locked-by-other` — ключ у другого

### Pilot
`id`, `taskId`, `developerId`, `kpi`, `status`, `mentorId?`

**status:** `active` → `awaiting_confirm` → `confirmed` | `failed`

### Key (киллерфича)
`id`, `painId`, `painLabel`, `industry`, `holderDeveloperId`, `grantedAt`, `expiresAt`, `daysLeft`, `confirmedEffect`, `revoked?`

Правило: **одна активная боль (`painId` + `industry`) = один ключ**. Срок 30 дней. Похожие заказы только держателю. Провал KPI / истечение → revoke.

## Сквозной happy-path

1. Entrepreneur: register → role → format → (gosuslugi) → создать Task (upload или roadmap) → publish.
2. Backend: AI-флаги на ТЗ; matching → список DeveloperProfile.
3. Entrepreneur: смотрит `/developers/{id}`, стартует Pilot с KPI из Task.
4. Developer: видит заказ в ленте (`access` по ключам), ведёт Pilot → `awaiting_confirm`.
5. Entrepreneur: `POST /pilots/{id}/confirm` → backend выдаёт Key на 30 дней.
6. Другие разработчики по этой боли видят `locked-by-other`.

## Что не в scope сейчас

Микрообучение, полноценный escrow-шлюз, junior+mentor (позже поверх ключей).
