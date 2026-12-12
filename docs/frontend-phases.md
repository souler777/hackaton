# Frontend: фазы и владение

Ветка: `front`. Перед задачей: `git pull`. Каждая задача фазы 1 = отдельный commit.

**Роли:**
- **Customer (напарник / elusive666999)** — вертикаль заказчика
- **Dev (souler777)** — вертикаль разработчика

Коммиты: `feat(customer):` / `feat(developer):` / `chore(frontend):` / `docs:`

Критерий демо: заказчик создал боль → увидел разработчиков → подтвердил пилот → у Dev ключ на 30 дней → у другого разработчика заказы по этой боли `locked`.

---

## Фаза 0 — Общий скелет (сделано)

Цель: кликабельный каркас без бизнес-логики. Дизайн не трогаем.

Скелет:
- `frontend/` Nuxt app
- layouts: `default`, `auth`, `entrepreneur`, `developer` (пункты шапок как в ТЗ)
- все роуты — wireframe «заголовок + placeholder»
- CSS variables-заглушки
- `stores/auth.ts` минимум
- пустые `mocks/` + типы
- структура папок с владельцами (см. ниже)

DoD: `npm run dev`, навигация обеих шапок живая.

| Роут | Владелец после фазы 0 |
|------|------------------------|
| `/`, `/auth/*`, `/onboarding/*` | Customer |
| `/entrepreneur/**` | Customer |
| `/developer/**`, `/developers/[id]` | Dev |

---

## Фаза 1A — Customer: вертикаль Заказчик

Только свои папки: `pages/auth`, `pages/onboarding`, `pages/entrepreneur`, `components/domain/task`, `components/domain/match`, моки `tasks` / match / ai.

Порядок (1 пункт = 1 commit):

1. **Auth + онбординг** — login/register; роль; соло/компания; мок Госуслуг; auth store; редирект по роли.
2. **Путь ТЗ** — «залить файл» vs «собрать на сайте».
3. **Roadmap ТЗ** — проблема → боли → ограничения → KPI → условия; AI-панель; вердикт «нереалистично» блокирует/варнит publish. Дальше по продукту: рокировка до пилота, таймер смысла / тишина / заморозка, ключ 14 дней (см. `docs/product.md`, `docs/domain.md`).
4. **Мои задачи** — карточки: статус, pain, AI-флаги, статус подбора.
5. **Страница проблемы** — полное ТЗ + AI-замечания + статус матчинга.
6. **Разработчики** — список (мок score + категории); ссылка на `/developers/[id]` (страницу профиля рисует Dev).
7. **Пилоты заказчика** — KPI, статусы, «Подтвердить результат» → `grantFromPilot` / mock key.
8. **Профиль заказчика** — данные + флаг верификации компании.

Не делает: Keys UI, категории экспертности, upload proofs разработчика, шапку developer.

---

## Фаза 1B — Dev: вертикаль Разработчик

Только: `pages/developer`, `pages/developers`, `components/domain/expertise|keys|proof`, моки expertise / keys / orders / proofs.

Порядок (1 пункт = 1 commit):

1. **Профиль / доказательства** — проекты, сертификаты, репозитории (upload/список) → mock store.
2. **Мои категории** — score, AI-вердикт (`expert` / `partial` / `weak`), evidence; empty/filled.
3. **Заказы** — лента под экспертность: бюджет, сроки, match %; `open` / `exclusive-you` / `locked-by-other`.
4. **Ключи (киллер)** — активные ключи: боль, отрасль, дней, эффект; история revoke; empty: «ключей нет — закрой пилот».
5. **Пилоты разработчика** — задачи, KPI, ожидание confirm заказчиком.
6. **Публичная `/developers/[id]`** — категории, кейсы, ключи.
7. **Уведомления** — бейдж в layout (мелкий commit + пинг Customer, если трогаете layout).

Не делает: roadmap ТЗ, онбординг, «Мои задачи» заказчика, экран подбора со стороны предпринимателя.

**Стык Pilot ↔ Key:** Customer жмёт «Подтвердить KPI» → `useKeysStore().grantFromPilot(pilotId)` → в keys появляется ключ → экраны Keys/Orders у Dev это видят без правок Vue Customer.

---

## Фаза 2 — Дизайн на скелет

Когда макет готов: один меняет токены + `components/ui/*` + spacing в layouts. Второй — дыры в сценарии и адаптив. Domain-страницы не переписывать ради «красоты».

---

## Фаза 3 — Склейка демо

1. Customer: регистрация → ТЗ → матч → пилот → confirm.
2. Dev: тот же mock-state → ключ + locked заказы у «другого» разработчика.
3. Docs + деплой публичной ссылки.

---

## Владение файлами

```
frontend/
  layouts/                 # Shared, редко
  components/ui/           # Shared, редко (Phase 2)
  stores/auth.ts           # Customer пишет; Dev читает
  stores/tasks.ts          # Customer
  stores/developer.ts      # Dev
  stores/keys.ts           # Dev (Customer → grantFromPilot)
  mocks/tasks.ts           # Customer
  mocks/developers.ts      # Dev
  mocks/keys.ts            # Dev + событие от пилота
  pages/auth|onboarding|entrepreneur/   # Customer
  pages/developer|developers/           # Dev
  components/domain/task|match/         # Customer
  components/domain/expertise|keys|proof/  # Dev
  components/domain/pilot/PilotCard.vue # кто первый понадобится
```

API-контракт для живого бэка: [api.md](./api.md), [openapi.yaml](./openapi.yaml). Пока — mocks с теми же shape, что в OpenAPI.
