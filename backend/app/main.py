import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1 import router as v1_router
from app.core.config import Settings, get_settings
from app.core.errors import install_error_handlers
from app.db.base import Base
from app.db.session import make_engine, make_sessionmaker

log = logging.getLogger("app")


SWAGGER_GUIDE = """
Контракт: `docs/openapi.yaml`. Над каждым телом запроса есть список **Examples** — готовые примеры под демо-данные.

### Как начать
1. `POST /api/v1/auth/login` → пример из списка → **Execute** → скопируйте `accessToken`.
2. Кнопка **Authorize** вверху → вставьте токен (без слова `Bearer`).

### Демо-аккаунты (пароль `demo1234`)
| Email | Роль | Что есть |
|---|---|---|
| `demo@example.com` | заказчик | задачи `task-1`, `task-2`, черновик `task-3`; пилот `pilot-1` ждёт подтверждения |
| `owner@example.com` | заказчик | открытые задачи `task-quality`, `task-downtime`; `task-claims`, `task-churn` под ключами |
| `maxim@example.com` | разработчик `dev-1` | ключ `key-claims` → заказ `task-claims` = `exclusive-you` |
| `anna@example.com` | разработчик `dev-2` | те же заказы видит `locked-by-other` |
| `ilya@example.com` | разработчик `dev-3` | ключ `key-churn`, исполнитель `pilot-1` |

### Файлы для загрузки — папка `backend/examples/`
- `tz/01-razbor-zhalob.txt`, `tz/02-prognoz-sprosa.md`, `tz/03-sverka-nakladnyh.docx` → `POST /tasks/upload`, затем `POST /tasks/{id}/publish`
- `tz/04-hr-bot-plohoe-tz.txt` → загрузится, но publish вернёт `400 task_unrealistic`
- `projects/shop-bot.zip` → `POST /code-reviews/upload` (consent = true): проект с заложенными ошибками

### Сценарии
- **Регистрация:** `POST /auth/magic-link` со своей почтой → код из письма в `POST /auth/magic-link/verify` → Authorize → `PATCH /auth/me/onboarding` (тип аккаунта).
- **Задача:** под `demo@` → `POST /tasks` (пример «Хорошее ТЗ») → `POST /tasks/{id}/publish` → `GET /tasks/{id}/matches`.
- **Чат → работа → ключ:** под `owner@` → `POST /chats` (`taskId` + `developerId` из подборки) → переписка `POST /chats/{id}/messages` (ответ — под `anna@`) → `POST /pilots` (`taskId`, `developerId`) → под `anna@` `POST /pilots/{id}/submit` → под `owner@` `POST /pilots/{id}/confirm`. Разработчик может сам откликнуться на заказ: `POST /chats` с одним `taskId`.
- **Быстрый ключ и чат:** под `demo@` → `POST /pilots/pilot-1/confirm` → в ответе ключ Ильи на 14 дней и `chatId` → `POST /chats/{chatId}/messages`; ответ Ильи — под `ilya@`.
- **Проверка кода:** под разработчиком `POST /code-reviews` или загрузка ZIP → `GET /code-reviews/{id}` до `done` (3–5 минут).
"""


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        engine = make_engine(settings)
        app.state.engine = engine
        app.state.sessionmaker = make_sessionmaker(engine)
        if settings.AUTO_CREATE_TABLES:
            from app import models as _models  # noqa: F401  register tables

            async with engine.begin() as conn:
                await conn.run_sync(Base.metadata.create_all)
        if settings.SEED_DEMO:
            from app.seed import seed_if_empty

            if await seed_if_empty(app.state.sessionmaker):
                log.info("Demo data seeded (password demo1234)")
        from app.services.code_review.worker import ReviewQueue

        app.state.review_queue = ReviewQueue(app.state.sessionmaker)
        await app.state.review_queue.start()
        yield
        await app.state.review_queue.stop()
        await engine.dispose()

    app = FastAPI(
        title="Синтез API",
        version="1.0.0",
        description=SWAGGER_GUIDE,
        lifespan=lifespan,
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    install_error_handlers(app)
    app.include_router(v1_router, prefix="/api/v1")

    @app.get("/health", tags=["system"])
    async def health():
        from app.services.ai import get_ai

        return {"status": "ok", "ai": get_ai().name}

    return app


app = create_app()
