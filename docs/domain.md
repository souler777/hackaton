# Домен и сценарии

Бренд продукта: **Синтез**.  
Обзор функционала простым языком: [product.md](./product.md).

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
`id`, `title`, `industry`, `pain`, `constraints`, `expectedResult`, `kpi`, `status`, `aiFlags[]`, `unrealistic?`, `entrepreneurId`, `painId?`

Дополнительно для «живых заявок» (логика продукта / бэка):

- `publishedAt` / `expiresAt` — таймер смысла  
- `editCount` — для заморозки при бесконечных правках  
- `frozen?` / `frozenReason?`  
- `lastQuestionAt` / `lastAnswerAt` — право на тишину  

**status:** `draft` → `published` → `matching` → `in_pilot` → `done`  
(+ опционально `frozen` / `expired` как терминальные/пауза)

**Roadmap создания:** проблема → боли → ограничения → **KPI** → **условия**.  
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

### RoleSwap (рокировка перед пилотом)
Мини-сессия до старта Pilot:

- предприниматель отвечает «как исполнитель»;
- разработчик отвечает «как владелец бизнеса»;
- статус: `pending` → `passed` | `failed`.

Без `passed` пилот не стартует.

### Chat (переписка после пилота)
`id`, `taskId`, `pilotId?`, участники (заказчик и разработчик), `lastMessage?`, `unreadCount`; сообщения: `senderRole` (`entrepreneur`|`developer`|`system`), `text`, `createdAt`.

Понравился пилот → confirm KPI → система открывает чат, чтобы стороны договорились о следующих шагах. Один чат на пару «задача + разработчик».

### CodeReview (проверка проекта разработчика)
`id`, `developerId`, `proofId?`, `source` (`github`|`upload`), `repoUrl?`, `name`, `commit?`, `status`, `stage`, `progress`, `overallScore?`, `level?`, `report?`

Публичный отчёт по коду проекта: паспорт (стек, объём, активность), 8 шкал и общий балл, проблемы с файлом и строкой
(подтверждённые второй моделью), безопасность (секреты, уязвимые зависимости), подлинность (форк, доли коммитов,
попытки повлиять на AI), готовность к продакшену, текст для бизнеса. Баллы считает сервер. Готовый отчёт усиливает
компетенции разработчика (`ExpertiseCategory.evidenceIds` содержит id отчёта).

### Pilot
`id`, `taskId`, `developerId`, `kpi`, `status`, `mentorId?`

**status:** `active` → `awaiting_confirm` → `confirmed` | `failed`

### Key (киллерфича)
`id`, `painId`, `painLabel`, `industry`, `holderDeveloperId`, `grantedAt`, `expiresAt`, `daysLeft`, `confirmedEffect`, `revoked?`, `lastOrderTouchAt?`

Правила:

- одна активная боль (`painId` + `industry`) = один ключ;
- срок **14 дней**;
- нельзя купить / продать / передать;
- ~**5 дней** без касания эксклюзивных заказов → предупреждение → revoke;
- похожие заказы: держатель видит `exclusive-you`, остальные — `locked-by-other`;
- провал KPI / истечение / AFK → revoke.

## Сквозной happy-path

1. Entrepreneur: email → письмо с magic link → переход по ссылке → выбор типа аккаунта (role) → format → (gosuslugi) → создать Task (upload или roadmap) → AI-вердикт → publish.
2. Backend: AI-флаги на ТЗ; matching → список DeveloperProfile по evidence.
3. Entrepreneur: смотрит `/developers/{id}`, инициирует связку.
4. Обе стороны проходят **рокировку** → старт Pilot с KPI из Task.
5. Developer: ведёт Pilot, шлёт демки → `awaiting_confirm`.
6. Entrepreneur: confirm KPI → backend при выполнении условий выдаёт Key на **14 дней** и открывает **чат** с разработчиком.
7. Другие разработчики по этой боли видят `locked-by-other`, пока ключ жив и держатель активен.

## Подписка (рутина, не сила рынка)

Платные ассистенты (AI) для обеих ролей — см. [product.md](./product.md).  
Не влияют на выдачу заказов, match % и выдачу ключа.

## Что не в scope сейчас

Микрообучение, полноценный escrow-шлюз, junior+mentor как отдельный модуль (позже поверх подтверждённых пилотов), монетизация ключа.
