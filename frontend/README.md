# Frontend «Ключ»

Ветка: `front`. Nuxt 4 (SPA, `ssr: false`), Vue 3, Pinia. Контракт API: `../docs/api.md`, живая схема — `https://www.dartyr.fun/sintez/openapi.json`.

```bash
cd frontend
npm install
npm run dev            # http://localhost:3000
```

API по умолчанию — задеплоенный бэкенд `https://www.dartyr.fun/sintez/api/v1`.
Для локального бэка: `NUXT_PUBLIC_API_BASE=http://localhost:8000/api/v1 npm run dev` (см. `.env.example`).
CORS бэка пускает `http://localhost:3000` и `https://keyru.vercel.app`.

Демо-аккаунты (пароль `demo1234`): `demo@example.com` — предприниматель, `maxim@example.com` — разработчик с ключом.

## Устройство

| Папка | Что внутри |
|-------|------------|
| `composables/useApi.ts` | `api()` — fetch с Bearer-токеном, авто-refresh на 401, ошибки `{detail, code}` → `ApiError` с русским текстом |
| `stores/` | `auth` (JWT + пользователь, онбординг), `tasks`, `developer`, `keys`, `pilots`, `notifications` — всё на реальном API |
| `middleware/auth.global.ts` | публичные страницы, порядок онбординга, доступ к кабинетам по роли |
| `layouts/` | `default` (лендинг), `auth` (вход и онбординг с шагами), `entrepreneur`, `developer` |
| `components/ui/` | дизайн-система: `Hero`, `StatTile`, `Seg`, `CountUp`, `Countdown`, `Skeleton`, `ToastHost` |
| `components/domain/` | `MatchRow`, `RoleSwap`, `PilotCard`, `CompetenceList`, `ReviewProgress`, `Notifications` |
| `utils/` | подписи статусов, шаги конструктора ТЗ, вопросы рокировки |

Анимации без библиотек: переходы страниц, `v-reveal` (появление при скролле), выезд строк заголовков, счётчики `UiCountUp`, живые таймеры ключей, скелетоны; всё отключается при `prefers-reduced-motion`.

## Сценарий

1. Регистрация / вход (пароль или magic link `/auth/magic?token=`) → роль → формат → Госуслуги (для компании, обмен имитируется).
2. Разработчик: проверка кода (GitHub или ZIP) → профиль компетенций.
3. Предприниматель: конструктор ТЗ в 5 шагов или загрузка DOCX/TXT → AI-вердикт → публикация → подбор.
4. Рокировка ролей (обе стороны отвечают «на месте другого») → пилот с KPI.
5. Разработчик отправляет результат → предприниматель подтверждает KPI → разработчик получает ключ на боль (14 дней).

Макет: Figma «Ключ» (экспорт — `Untitled.pdf`, в репозиторий не кладём).
