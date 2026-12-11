# Архитектура (актуальная)

## Стек
- **Frontend:** Nuxt 4 + Vue 3 + Pinia + PrimeVue 4 + shadcn-vue + Tailwind CSS v4
- **Backend:** FastAPI (основной API) + Go (матчинг, репутация, эскроу)
- **База:** PostgreSQL
- **AI:** GigaChat / YandexGPT
- **Интеграции:** Госуслуги, GitHub API

## Высокоуровневая схема

```
[Nuxt 4]
    ↓
[FastAPI]
   ↓         ↓
[PostgreSQL]  [Go Services]
               ├── Matching & Reputation
               └── Escrow & Pilots
```

Подробная архитектура продукта — в [product-architecture.md](product-architecture.md).
