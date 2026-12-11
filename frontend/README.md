# Frontend — Код внедрения

Nuxt shell (Phase 0). Клиабельный каркас без бизнес-логики.

## Запуск

```bash
cd frontend
npm install
npm run dev
```

Откроется `http://localhost:3000`.

## Владение

См. `docs/frontend-ownership.md` в корне репо.

- **Customer (напарник):** `pages/auth|onboarding|entrepreneur`, `stores/tasks`, `mocks/tasks`
- **Dev (вы):** `pages/developer|developers`, `stores/developer|keys`, `mocks/keys|orders|…`
- **Shared осторожно:** `layouts/`, `components/ui/`, контракт Pilot → Key

## Киллерфича

«Один ключ на боль» — UI: `/developer/keys`, состояния заказов на `/developer/orders`.
