import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse

from app.api.v1 import router as v1_router
from app.core.config import Settings, get_settings
from app.core.errors import install_error_handlers
from app.db.base import Base
from app.db.session import make_engine, make_sessionmaker

log = logging.getLogger("app")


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
        yield
        await engine.dispose()

    app = FastAPI(
        title="Синтез API",
        version="1.0.0",
        description="Контракт: docs/openapi.yaml (ветка docs). Ключ TTL 14 дней, AFK 5 дней. AI только через backend.",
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

    magic_page = Path(__file__).parent / "web" / "magic.html"

    @app.get("/magic", include_in_schema=False, response_class=HTMLResponse)
    async def magic_test_page():
        """Test landing for the magic link (MAGIC_LINK_URL) until the frontend page exists."""
        return HTMLResponse(magic_page.read_text(encoding="utf-8"))

    return app


app = create_app()
