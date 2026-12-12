# Frontend

Ветка: `front`. Контракт API: `../docs/api.md`, `../docs/openapi.yaml`.

```bash
cd frontend
npm install
npm run dev
```

`NUXT_PUBLIC_API_BASE=http://localhost:8000/api/v1` (см. `docs/architecture.md`).

Пока бэк не подключён — данные из `mocks/`. Типы в `types/models.ts` = схемы OpenAPI.

Фазы и владение папками: [`docs/frontend-phases.md`](../docs/frontend-phases.md).

Бренд в UI: **«Сплав»** (логотип в шапках). Фича «ключ на боль» — отдельно, название не путаем.

## Фаза 1B

Экраны разработчика сверстаны по [Figma](https://www.figma.com/design/ylHPBBNlaYuEtBDwKntuGI/Untitled): кабинет, доказательства, компетенции, лента заказов (`open` / `exclusive-you` / `locked-by-other`), ключи, пилоты, публичный `/developers/[id]`, уведомления с бейджем.

Папки заказчика (`pages/auth`, `pages/onboarding`, `pages/entrepreneur`, `components/domain/task`, `components/domain/match`) в этой фазе не меняются. Подтверждение KPI у заказчика вызывает `useKeysStore().grantFromPilot(pilotId)`.
