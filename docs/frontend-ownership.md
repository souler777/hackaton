# Frontend ownership

Ветка: `front`. Коммиты часто, Google-style prefixes. Перед задачей: `git pull`, смотреть чужие коммиты.

## Префиксы коммитов

- `chore(frontend): …` — скелет, тулинг
- `feat(customer): …` — вертикаль заказчика
- `feat(developer): …` — вертикаль разработчика
- `docs: …` — документация
- `fix(…): …` / `style(…): …` — по необходимости

## Фаза 0 — скелет (сделано)

Nuxt app, layouts (default/auth/entrepreneur/developer), все роуты-wireframe, CSS variables, `stores/auth` + stubs, пустые mocks/types, docs.

DoD: `npm run dev`, живые шапки обеих ролей.

## Фаза 1A — Customer (напарник)

Папки: `pages/auth`, `pages/onboarding`, `pages/entrepreneur`, `components/domain/task|match`, `mocks/tasks` (+ ai/match по необходимости), пишет `stores/auth` и `stores/tasks`.

Порядок (1 commit = 1 пункт): auth/онбординг → путь ТЗ → roadmap+AI → мои задачи → страница проблемы → список разработчиков (ссылка на `/developers/[id]`) → пилоты + confirm KPI → профиль.

Не трогает: Keys UI, категории, proofs, developer layout.

## Фаза 1B — Dev (вы)

Папки: `pages/developer`, `pages/developers`, `components/domain/expertise|keys|proof`, `stores/developer`, `stores/keys` (+ `grantFromPilot`), mocks: developers/keys/orders/proofs/expertise.

Порядок: профиль/доказательства → категории → заказы (open/exclusive/locked) → ключи → пилоты → `/developers/[id]` → уведомления (бейдж).

Не трогает: roadmap ТЗ, онбординг, «Мои задачи» заказчика.

## Стык Pilot ↔ Key

Customer жмёт «Подтвердить результат» → вызывает `useKeysStore().grantFromPilot(pilotId)` → mock key появляется → экраны Keys/Orders у Dev это видят **без правок Vue-файлов напарника**.

## Shared (по договорённости)

- `layouts/` — редко; бейдж уведомлений — мелкий commit + пинг
- `components/ui/` — Phase 2
- `components/domain/pilot/PilotCard.vue` — кто первый понадобится

## Фаза 2 — дизайн на скелет

Токены + `components/ui` + spacing в layouts. Domain-страницы не переписывать ради красоты.

## Фаза 3 — склейка демо

1. Customer: рег → ТЗ → матч → пилот → confirm.
2. Dev: ключ + locked у «другого» разработчика.
3. Docs + публичный деплой.
