from __future__ import annotations

from typing import Literal, Optional

from pydantic import BaseModel, EmailStr, Field

UserRole = Literal["entrepreneur", "developer"]
WorkFormat = Literal["solo", "company"]
TaskStatus = Literal["draft", "published", "matching", "in_pilot", "done"]
PilotStatus = Literal["active", "awaiting_confirm", "confirmed", "failed"]
OrderAccess = Literal["open", "exclusive-you", "locked-by-other"]
ExpertiseLevel = Literal["expert", "partial", "weak"]
ProofKind = Literal["project", "certificate", "repo"]


class User(BaseModel):
    id: str
    email: EmailStr
    role: Optional[UserRole] = None
    workFormat: Optional[WorkFormat] = None
    companyVerified: bool = False
    displayName: str


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str
    displayName: str


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenPair(BaseModel):
    accessToken: str
    refreshToken: str


class AuthResponse(TokenPair):
    user: User


class OnboardingPatch(BaseModel):
    role: UserRole
    workFormat: WorkFormat
    companyVerified: bool = False


class Task(BaseModel):
    id: str
    title: str
    industry: str
    pain: str
    constraints: str
    expectedResult: str
    kpi: str
    status: TaskStatus
    aiFlags: list[str] = Field(default_factory=list)
    unrealistic: bool = False
    entrepreneurId: str
    painId: Optional[str] = None


class TaskWrite(BaseModel):
    title: Optional[str] = None
    industry: Optional[str] = None
    pain: Optional[str] = None
    constraints: Optional[str] = None
    expectedResult: Optional[str] = None
    kpi: Optional[str] = None


class AiTaskReview(BaseModel):
    aiFlags: list[str]
    unrealistic: bool
    hints: list[str]


class Proof(BaseModel):
    id: str
    developerId: str
    kind: ProofKind
    title: str
    url: Optional[str] = None
    note: Optional[str] = None


class ProofWrite(BaseModel):
    kind: ProofKind
    title: str
    url: Optional[str] = None
    note: Optional[str] = None


class ExpertiseCategory(BaseModel):
    id: str
    name: str
    score: float
    verdict: ExpertiseLevel
    evidenceIds: list[str]
    aiRationale: str


class DeveloperProfile(BaseModel):
    id: str
    userId: str
    name: str
    company: Optional[str] = None
    categories: list[ExpertiseCategory] = Field(default_factory=list)
    proofIds: list[str] = Field(default_factory=list)
    activeKeyIds: list[str] = Field(default_factory=list)


class MatchItem(BaseModel):
    developerId: str
    matchPercent: float
    rationale: str
    categories: list[str] = Field(default_factory=list)


class OrderCard(BaseModel):
    id: str
    taskId: str
    title: str
    pain: str
    industry: str
    budget: str
    deadline: str
    matchPercent: float
    access: OrderAccess
    keyHolderId: Optional[str] = None


class Pilot(BaseModel):
    id: str
    taskId: str
    developerId: str
    kpi: str
    status: PilotStatus
    mentorId: Optional[str] = None


class PilotCreate(BaseModel):
    taskId: str
    developerId: str
    kpi: Optional[str] = None
    mentorId: Optional[str] = None


class Key(BaseModel):
    id: str
    painId: str
    painLabel: str
    industry: str
    holderDeveloperId: str
    grantedAt: str
    expiresAt: str
    daysLeft: int
    confirmedEffect: str
    revoked: bool = False


class ConfirmPilotResponse(BaseModel):
    pilot: Pilot
    key: Key


class Notification(BaseModel):
    id: str
    type: str
    text: str
    read: bool
    createdAt: str
