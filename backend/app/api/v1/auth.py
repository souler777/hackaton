from typing import Annotated

from fastapi import APIRouter, Body
from sqlalchemy import select

from app.api import examples as EX
from app import models as m
from app.api.deps import CurrentUser, Session
from app.core.errors import ApiError, conflict
from app.core.security import decode_token, hash_password, token_pair, verify_password
from app.schemas import convert
from app.schemas.models import (
    AuthResponse,
    LoginRequest,
    MagicLinkRequest,
    MagicLinkSent,
    MagicLinkVerify,
    OnboardingPatch,
    RefreshRequest,
    RegisterRequest,
    TokenPair,
    User,
)
from app.services import magic_links

router = APIRouter()


@router.post("/auth/register", response_model=AuthResponse, status_code=201)
async def register(body: Annotated[RegisterRequest, Body(openapi_examples=EX.REGISTER)], session: Session):
    email = body.email.lower()
    if (await session.execute(select(m.User).where(m.User.email == email))).scalars().first():
        raise conflict("email_taken", "Пользователь с таким email уже есть.")
    user = m.User(
        email=email,
        password_hash=hash_password(body.password),
        display_name=body.displayName.strip() or email.split("@")[0],
    )
    session.add(user)
    await session.flush()
    return AuthResponse(user=convert.user(user), **token_pair(user.id))


@router.post("/auth/login", response_model=AuthResponse)
async def login(body: Annotated[LoginRequest, Body(openapi_examples=EX.LOGIN)], session: Session):
    user = (await session.execute(select(m.User).where(m.User.email == body.email.lower()))).scalars().first()
    # Magic-link accounts have no password: they sign in by link only.
    if not user or not user.password_hash or not verify_password(body.password, user.password_hash):
        raise ApiError(401, "invalid_credentials", "Неверный email или пароль.")
    return AuthResponse(user=convert.user(user), **token_pair(user.id))


@router.post(
    "/auth/magic-link",
    response_model=MagicLinkSent,
    status_code=202,
    responses={429: {"description": "too_many_requests"}, 502: {"description": "email_send_failed"}},
)
async def request_magic_link(body: Annotated[MagicLinkRequest, Body(openapi_examples=EX.MAGIC_LINK)], session: Session):
    """Registration / sign-in step 1: email a one-time link. Same answer for known and new emails."""
    return MagicLinkSent(**await magic_links.request_link(session, body.email, body.displayName))


@router.post("/auth/magic-link/verify", response_model=AuthResponse, responses={400: {"description": "magic_link_invalid | magic_link_used | magic_link_expired"}})
async def verify_magic_link(body: Annotated[MagicLinkVerify, Body(openapi_examples=EX.MAGIC_VERIFY)], session: Session):
    """Step 2: the link's token → tokens. New email → account with role=null (next: choose account type)."""
    user, _ = await magic_links.verify(session, body.token)
    return AuthResponse(user=convert.user(user), **token_pair(user.id))


@router.post("/auth/refresh", response_model=TokenPair)
async def refresh(body: Annotated[RefreshRequest, Body(openapi_examples=EX.REFRESH)], session: Session):
    user_id = decode_token(body.refreshToken, "refresh")
    if not user_id or not await session.get(m.User, user_id):
        raise ApiError(401, "invalid_refresh_token", "Refresh-токен недействителен или истёк.")
    return TokenPair(**token_pair(user_id))


@router.get("/auth/me", response_model=User)
async def me(user: CurrentUser):
    return convert.user(user)


@router.patch("/auth/me/onboarding", response_model=User)
async def onboarding(body: Annotated[OnboardingPatch, Body(openapi_examples=EX.ONBOARDING)], user: CurrentUser, session: Session):
    if user.role and user.role != body.role:
        raise conflict("role_locked", "Роль уже выбрана; для другой роли нужен отдельный аккаунт.")
    user.role = body.role
    # The account type can be saved alone (role screen); the work format comes on the next screen.
    if body.workFormat is not None:
        user.work_format = body.workFormat
    if body.companyVerified is not None or body.workFormat is not None:
        # Company verification is a Gosuslugi mock on the prototype; solo never counts as verified.
        user.company_verified = bool(body.companyVerified) if user.work_format == "company" else False
    if body.role == "developer":
        profile = (
            await session.execute(select(m.DeveloperProfile).where(m.DeveloperProfile.user_id == user.id))
        ).scalars().first()
        if profile is None:
            session.add(m.DeveloperProfile(user_id=user.id, name=user.display_name))
    await session.flush()
    return convert.user(user)
