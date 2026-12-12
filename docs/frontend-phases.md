# Frontend: фазы и владение

Ветка: `front`. Перед задачей: `git pull`.  

**API по умолчанию:** `https://www.dartyr.fun/sintez/api/v1` (`NUXT_PUBLIC_API_BASE`).  
Клиент: `composables/useApi.ts`. Контракт: [api.md](./api.md), [openapi.yaml](./openapi.yaml).

**Роли:**
- **Customer** — вертикаль заказчика
- **Dev** — вертикаль разработчика

Коммиты: `feat(customer):` / `feat(developer):` / `chore(frontend):` / `docs:`

Критерий демо: заказчик создал боль → увидел разработчиков → рокировка → подтвердил пилот → у Dev ключ на **14** дней → у другого разработчика заказы по этой боли `locked`.

---

## Фаза 0 — Общий скелет (сделано)

Nuxt app, layouts, роуты, CSS variables, `stores/auth`, пустые mocks/types, ownership папок.

DoD: `npm run dev`, навигация обеих шапок живая.

---

## Фаза 1A — Customer: вертикаль Заказчик

Папки: `pages/auth`, `pages/onboarding`, `pages/entrepreneur`, `components/domain/task|match`, mocks tasks/match/ai.

1. Auth + онбординг — **подключено к API**
2. Путь ТЗ — файл vs конструктор
3. Roadmap ТЗ + AI-панель — **ai-review/publish через API**
4. Мои задачи — **list через API** (+ fallback mocks)
5. Страница проблемы
6. Разработчики (мок score; профиль рисует Dev)
7. Пилоты заказчика → confirm → ключ (пока mock `grantFromPilot` → заменить ответом API)
8. Профиль заказчика

Не делает: Keys UI, категории, proofs, шапку developer.

---

## Фаза 1B — Dev: вертикаль Разработчик (UI сделан на mocks)

Папки: `pages/developer`, `pages/developers`, `components/domain/expertise|keys|proof`, mocks expertise/keys/orders/proofs.

1. Профиль / доказательства  
2. Категории экспертности  
3. Заказы (`open` / `exclusive-you` / `locked-by-other`) — **следующий шаг: `GET /orders`**  
4. Ключи — TTL 14 / AFK touch — **`GET /keys/me`, `POST .../touch`**  
5. Пилоты разработчика  
6. Публичная `/developers/[id]`  
7. Уведомления  

**Стык Pilot ↔ Key:** Customer confirm → ответ API `{ pilot, key }` (на моке — `grantFromPilot`).

---

## Фаза 2 — Дизайн / PWA

Токены, layouts, адаптив. PWA: `public/manifest.webmanifest`, `sw.js`, `plugins/pwa.client.ts`.

---

## Фаза 3 — Склейка демо

1. Customer: регистрация (prod API) → ТЗ → матч → role-swap → пилот → confirm.
2. Dev: ключ 14 дней + locked заказы у «другого».
3. Доки актуальны; фронт на Vercel → prod API.

---

## Админка модерации (отдельный трек)

`pages/admin/**` — роль `support` / `moderator`.

1. Очередь демок (`pending_moderation`) — approve / reject / request_changes.  
2. Очередь чатов при `riskFill ≥ 60` или critical.  
3. Без поллинга AI с клиента: только список кейсов + detail (poll админки ок раз в N сек или WS).

Контракт: [product.md](./product.md) § демки/чат, [api.md](./api.md) § Admin.

---

## Владение файлами

```
frontend/
  composables/useApi.ts      # shared client
  layouts/                   # Shared
  components/ui/             # Shared
  stores/auth.ts             # Customer пишет; Dev читает
  stores/tasks.ts            # Customer
  stores/developer.ts        # Dev
  stores/keys.ts             # Dev
  mocks/*                    # fallback до полного API
  pages/auth|onboarding|entrepreneur/   # Customer
  pages/developer|developers/           # Dev
  components/domain/task|match/         # Customer
  components/domain/expertise|keys|proof/  # Dev
```
