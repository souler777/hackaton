from fastapi import APIRouter
from sqlalchemy import select

from app import models as m
from app.api.deps import CurrentUser, Session
from app.core.errors import ApiError, conflict
from app.core.security import decode_token, hash_password, token_pair, verify_password
from app.schemas import convert
from app.schemas.models import AuthResponse, LoginRequest, OnboardingPatch, RefreshRequest, RegisterRequest, TokenPair, User

router = APIRouter()


@router.post("/auth/register", response_model=AuthResponse, status_code=201)
async def register(body: RegisterRequest, session: Session):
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
async def login(body: LoginRequest, session: Session):
    user = (await session.execute(select(m.User).where(m.User.email == body.email.lower()))).scalars().first()
    if not user or not verify_password(body.password, user.password_hash):
        raise ApiError(401, "invalid_credentials", "Неверный email или пароль.")
    return AuthResponse(user=convert.user(user), **token_pair(user.id))


@router.post("/auth/refresh", response_model=TokenPair)
async def refresh(body: RefreshRequest, session: Session):
    user_id = decode_token(body.refreshToken, "refresh")
    if not user_id or not await session.get(m.User, user_id):
        raise ApiError(401, "invalid_refresh_token", "Refresh-токен недействителен или истёк.")
    return TokenPair(**token_pair(user_id))


@router.get("/auth/me", response_model=User)
async def me(user: CurrentUser):
    return convert.user(user)


@router.patch("/auth/me/onboarding", response_model=User)
async def onboarding(body: OnboardingPatch, user: CurrentUser, session: Session):
    if user.role and user.role != body.role:
        raise conflict("role_locked", "Роль уже выбрана; для другой роли нужен отдельный аккаунт.")
    user.role = body.role
    user.work_format = body.workFormat
    # Company verification is a Gosuslugi mock on the prototype; solo never counts as verified.
    user.company_verified = bool(body.companyVerified) if body.workFormat == "company" else False
    if body.role == "developer":
        profile = (
            await session.execute(select(m.DeveloperProfile).where(m.DeveloperProfile.user_id == user.id))
        ).scalars().first()
        if profile is None:
            session.add(m.DeveloperProfile(user_id=user.id, name=user.display_name))
    await session.flush()
    return convert.user(user)
