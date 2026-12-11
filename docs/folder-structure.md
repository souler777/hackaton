# Структура frontend (Phase 0)

Метки: **[Customer]** напарник · **[Dev]** вы · **[Shared]** по договорённости

```
frontend/
├── app.vue
├── nuxt.config.ts
├── package.json
├── assets/css/main.css          # [Shared] токены-заглушки
├── layouts/
│   ├── default.vue              # [Shared]
│   ├── auth.vue                 # [Customer] в основном
│   ├── entrepreneur.vue         # [Customer] шапка заказчика
│   └── developer.vue            # [Dev] шапка разработчика
├── pages/
│   ├── index.vue
│   ├── auth/                    # [Customer]
│   ├── onboarding/              # [Customer]
│   ├── entrepreneur/            # [Customer]
│   │   ├── tasks/
│   │   ├── developers.vue
│   │   ├── pilots.vue
│   │   ├── profile.vue
│   │   └── notifications.vue
│   ├── developer/               # [Dev]
│   │   ├── orders.vue
│   │   ├── categories.vue
│   │   ├── keys.vue             # киллерфича
│   │   ├── pilots.vue
│   │   ├── profile.vue
│   │   └── notifications.vue
│   └── developers/[id].vue      # [Dev] публичный профиль
├── components/
│   ├── ui/                      # [Shared] Phase 2
│   └── domain/
│       ├── task/                # [Customer]
│       ├── match/               # [Customer]
│       ├── expertise/           # [Dev]
│       ├── keys/                # [Dev]
│       ├── proof/               # [Dev]
│       └── pilot/               # кто первый
├── stores/
│   ├── auth.ts                  # [Customer] пишет; [Dev] читает
│   ├── tasks.ts                 # [Customer]
│   ├── developer.ts             # [Dev]
│   └── keys.ts                  # [Dev]; Customer → grantFromPilot
├── mocks/
│   ├── tasks.ts                 # [Customer]
│   ├── developers.ts            # [Dev]
│   ├── keys.ts                  # [Dev]
│   ├── expertise.ts             # [Dev]
│   ├── proofs.ts                # [Dev]
│   ├── orders.ts                # [Dev]
│   └── pilots.ts                # shared contract
└── types/models.ts              # shared types
```
