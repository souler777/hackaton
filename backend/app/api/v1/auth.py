from fastapi import APIRouter, HTTPException

from app.schemas.models import (
    AuthResponse,
    LoginRequest,
    OnboardingPatch,
    RegisterRequest,
    TokenPair,
    User,
)

router = APIRouter()

# In-memory stub — заменить на БД
_USERS: dict[str, User] = {}


@router.post("/auth/register", response_model=AuthResponse, status_code=201)
def register(body: RegisterRequest):
    uid = f"u-{len(_USERS) + 1}"
    user = User(id=uid, email=body.email, displayName=body.displayName)
    _USERS[uid] = user
    return AuthResponse(user=user, accessToken=f"tok-{uid}", refreshToken=f"ref-{uid}")


@router.post("/auth/login", response_model=AuthResponse)
def login(body: LoginRequest):
    user = next((u for u in _USERS.values() if u.email == body.email), None)
    if not user:
        raise HTTPException(401, detail="invalid_credentials")
    return AuthResponse(user=user, accessToken=f"tok-{user.id}", refreshToken=f"ref-{user.id}")


@router.post("/auth/refresh", response_model=TokenPair)
def refresh(body: dict):
    token = body.get("refreshToken", "ref-stub")
    uid = token.replace("ref-", "") if token.startswith("ref-") else "stub"
    return TokenPair(accessToken=f"tok-{uid}", refreshToken=f"ref-{uid}")


@router.get("/auth/me", response_model=User)
def me():
    if not _USERS:
        return User(id="u-stub", email="stub@example.com", displayName="Stub")
    return next(iter(_USERS.values()))


@router.patch("/auth/me/onboarding", response_model=User)
def onboarding(body: OnboardingPatch):
    user = me()
    user.role = body.role
    user.workFormat = body.workFormat
    user.companyVerified = body.companyVerified
    _USERS[user.id] = user
    return user
