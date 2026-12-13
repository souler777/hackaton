"""Pydantic schemas 1:1 with docs/openapi.yaml (branch docs). Field names stay camelCase as in the contract."""

from __future__ import annotations

from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, EmailStr, Field, field_validator

from app.core.passwords import check_password

UserRole = Literal["entrepreneur", "developer"]
WorkFormat = Literal["solo", "company"]
TaskStatus = Literal["draft", "published", "matching", "in_pilot", "done", "frozen", "expired"]
PilotStatus = Literal["active", "awaiting_confirm", "confirmed", "failed"]
OrderAccess = Literal["open", "exclusive-you", "locked-by-other"]
ExpertiseLevel = Literal["expert", "partial", "weak"]
ProofKind = Literal["project", "certificate", "repo"]
RoleSwapStatus = Literal["pending", "passed", "failed"]
RoleSwapSide = Literal["entrepreneur_as_developer", "developer_as_entrepreneur"]
TranslateDirection = Literal["tech_to_business", "business_to_tech"]


# ---------- auth ----------

class User(BaseModel):
    id: str
    email: EmailStr
    role: Optional[UserRole]
    workFormat: Optional[WorkFormat]
    companyVerified: bool
    displayName: str
    developerId: Optional[str] = Field(
        default=None,
        description="Id профиля разработчика (dev-…). Именно его ждут /tasks/{id}/matches, /chats, /pilots — не id пользователя.",
    )
    companyName: Optional[str] = None
    phone: Optional[str] = None


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128, description="Не короче 8 символов, буквы и цифры")
    displayName: str = Field(default="", max_length=200)

    @field_validator("password")
    @classmethod
    def _strong(cls, v: str) -> str:
        problem = check_password(v)
        if problem:
            raise ValueError(problem)
        return v


class ProfilePatch(BaseModel):
    displayName: Optional[str] = Field(default=None, min_length=1, max_length=200)
    companyName: Optional[str] = Field(default=None, max_length=300)
    phone: Optional[str] = Field(default=None, max_length=40)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class RefreshRequest(BaseModel):
    refreshToken: str


class TokenPair(BaseModel):
    accessToken: str
    refreshToken: str


class AuthResponse(TokenPair):
    user: User


class OnboardingPatch(BaseModel):
    role: UserRole
    workFormat: Optional[WorkFormat] = None
    companyVerified: Optional[bool] = None


class MagicLinkRequest(BaseModel):
    email: EmailStr
    displayName: Optional[str] = Field(default=None, max_length=200)


class MagicLinkSent(BaseModel):
    sent: bool
    expiresInMinutes: int
    devLink: Optional[str] = Field(default=None, description="Only when SMTP is not configured (testing).")


class MagicLinkVerify(BaseModel):
    token: str = Field(min_length=20, max_length=200)


# ---------- tasks ----------

class Task(BaseModel):
    id: str
    title: str
    industry: str
    pain: str
    constraints: str
    expectedResult: str
    kpi: str
    budget: Optional[int] = Field(default=None, description="Цена, которую заказчик готов заплатить, ₽ (null — по договорённости)")
    status: TaskStatus
    aiFlags: list[str]
    unrealistic: bool = False
    publishedForced: bool = Field(default=False, description="Опубликована вопреки вердикту AI")
    entrepreneurId: str
    painId: Optional[str] = None
    publishedAt: Optional[datetime] = None
    expiresAt: Optional[datetime] = None
    editCount: int = 0
    frozen: bool = False
    frozenReason: Optional[str] = None
    lastQuestionAt: Optional[datetime] = None
    lastAnswerAt: Optional[datetime] = None


class TaskWrite(BaseModel):
    title: Optional[str] = Field(default=None, max_length=1000)
    industry: Optional[str] = Field(default=None, max_length=200)
    pain: Optional[str] = Field(default=None, max_length=5000)
    constraints: Optional[str] = Field(default=None, max_length=5000)
    expectedResult: Optional[str] = Field(default=None, max_length=5000)
    kpi: Optional[str] = Field(default=None, max_length=2000)
    budget: Optional[int] = Field(default=None, ge=0, le=1_000_000_000)


class FreezeRequest(BaseModel):
    reason: Optional[str] = Field(default=None, max_length=500)


class AiTaskReview(BaseModel):
    aiFlags: list[str]
    unrealistic: bool
    hints: list[str]
    qualityScore: Optional[int] = None
    scores: Optional[dict[str, int]] = Field(
        default=None, description="Части оценки 0..100: completeness, result, conditions, pain, quality (детерминированно)"
    )


# ---------- developers ----------

class Proof(BaseModel):
    id: str
    developerId: str
    kind: ProofKind
    title: str
    url: Optional[str] = None
    note: Optional[str] = None


class ProofWrite(BaseModel):
    kind: ProofKind
    title: str = Field(min_length=1, max_length=300)
    url: Optional[str] = Field(default=None, max_length=1000)
    note: Optional[str] = Field(default=None, max_length=5000)


class ExpertiseCategory(BaseModel):
    id: str
    name: str
    score: float = Field(ge=0, le=100)
    verdict: ExpertiseLevel
    evidenceIds: list[str]
    aiRationale: str


class DeveloperProfile(BaseModel):
    id: str
    userId: str
    name: str
    company: Optional[str] = None
    categories: list[ExpertiseCategory]
    proofIds: list[str]
    activeKeyIds: list[str]


class DeveloperPatch(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=200)
    company: Optional[str] = Field(default=None, max_length=200)


# ---------- matching ----------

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
    constraints: str = ""
    kpi: str = Field(default="", description="Как измерим результат")
    expectedResult: str = Field(default="", description="Срок и формат результата")
    budgetRub: Optional[int] = None
    publishedForced: bool = False


# ---------- role swaps / pilots / keys ----------

class RoleSwap(BaseModel):
    id: str
    taskId: str
    developerId: str
    entrepreneurId: str
    status: RoleSwapStatus
    entrepreneurAnswers: Optional[list[str]] = None
    developerAnswers: Optional[list[str]] = None


class RoleSwapCreate(BaseModel):
    taskId: str
    developerId: str


class RoleSwapSubmit(BaseModel):
    asRole: RoleSwapSide
    answers: list[str] = Field(min_length=1, max_length=20)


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
    kpi: Optional[str] = Field(default=None, max_length=2000)
    mentorId: Optional[str] = None
    roleSwapId: Optional[str] = Field(default=None, description="Устарело: рокировка больше не нужна, договорённость — в чате")


class Key(BaseModel):
    id: str
    painId: str
    painLabel: str
    industry: str
    holderDeveloperId: str
    grantedAt: datetime
    expiresAt: datetime
    daysLeft: int
    confirmedEffect: str
    revoked: bool = False
    lastOrderTouchAt: Optional[datetime] = None


class ConfirmPilotResponse(BaseModel):
    pilot: Pilot
    key: Optional[Key] = None
    chatId: Optional[str] = Field(default=None, description="Чат с разработчиком, открытый после подтверждения")


class Notification(BaseModel):
    id: str
    type: str
    text: str
    read: bool
    createdAt: datetime


# ---------- AI assistants ----------

class DemoReviewRequest(BaseModel):
    pilotId: str
    demoText: Optional[str] = Field(default=None, max_length=20000)
    demoUrl: Optional[str] = Field(default=None, max_length=1000)


class DemoPreflightRequest(BaseModel):
    taskId: str
    demoText: str = Field(min_length=1, max_length=20000)


class DemoReviewResponse(BaseModel):
    coveragePercent: float
    strengths: list[str]
    gaps: list[str]
    summary: str


class TaskIdRequest(BaseModel):
    taskId: str


class PilotIdRequest(BaseModel):
    pilotId: str


class QuestionsResponse(BaseModel):
    questions: list[str]


class TranslateRequest(BaseModel):
    text: str = Field(min_length=1, max_length=10000)
    direction: TranslateDirection


class TranslateResponse(BaseModel):
    text: str


class SimilarPilot(BaseModel):
    pilotId: str
    taskTitle: str
    industry: str
    kpi: str
    similarity: float


class SimilarPilotsResponse(BaseModel):
    items: list[SimilarPilot]


class DigestItem(BaseModel):
    type: str
    text: str
    refId: Optional[str] = None


class DigestResponse(BaseModel):
    items: list[DigestItem]


class TaskRewriteRequest(BaseModel):
    taskId: str
    fields: Optional[list[str]] = Field(
        default=None, description="Поля текущего шага: title, industry, pain, constraints, kpi, expectedResult"
    )


class TaskRewriteSuggestion(BaseModel):
    field: str
    suggestion: str
    reason: str


class TaskRewriteResponse(BaseModel):
    suggestions: list[TaskRewriteSuggestion]


class PilotWeeklyResponse(BaseModel):
    summary: str
    askNext: list[str]


# ---------- code review ----------

CodeReviewStatus = Literal["queued", "fetching", "analyzing", "reviewing", "done", "failed"]


class CodeReviewCreate(BaseModel):
    githubUrl: str = Field(max_length=500, description="https://github.com/owner/repo (можно /tree/ветка)")
    proofId: Optional[str] = Field(default=None, description="Доказательство, к которому привязать отчёт")
    consent: bool = Field(description="Согласие отправить код на AI-анализ во внешние модели")


class CodeReview(BaseModel):
    id: str
    developerId: str
    proofId: Optional[str] = None
    source: Literal["github", "upload"]
    repoUrl: Optional[str] = None
    name: str
    commit: Optional[str] = None
    status: CodeReviewStatus
    stage: str
    progress: int
    errorCode: Optional[str] = None
    error: Optional[str] = None
    overallScore: Optional[int] = None
    level: Optional[Literal["junior", "middle", "senior"]] = None
    purpose: Literal["profile", "deliverable"] = Field(
        default="profile", description="profile — подтверждение навыков (публично); deliverable — результат работы (только участникам)"
    )
    pilotId: Optional[str] = None
    report: Optional[dict] = Field(
        default=None,
        description="Полный отчёт: passport, summary, scores, strengths, findings, security, hotspots, metrics, "
        "techDebtHours, productionReadiness, authenticity, platform, recommendations, models",
    )
    createdAt: datetime
    finishedAt: Optional[datetime] = None


# ---------- chats ----------

ChatSenderRole = Literal["entrepreneur", "developer", "system"]


class ChatCreate(BaseModel):
    """Either a pilot, or a task + developer (from the matches list or the order feed)."""

    pilotId: Optional[str] = Field(default=None, description="Пилот, по которому открыть чат")
    taskId: Optional[str] = Field(default=None, description="Задача (вместе с developerId)")
    developerId: Optional[str] = Field(
        default=None, description="Профиль разработчика dev-… (заказчик пишет из подборки); разработчику не нужен"
    )


class ChatParticipant(BaseModel):
    id: str = Field(description="entrepreneur: id пользователя; developer: id профиля разработчика")
    userId: str
    name: str


class FileInfo(BaseModel):
    id: str
    name: str
    size: int
    mime: str
    createdAt: datetime


class ChatMessage(BaseModel):
    id: str
    chatId: str
    senderRole: ChatSenderRole
    senderUserId: Optional[str] = None
    text: str
    createdAt: datetime
    mine: bool = Field(description="Сообщение текущего пользователя")
    file: Optional[FileInfo] = Field(default=None, description="Вложение: скачать через GET /files/{id}")


class ChatMessageCreate(BaseModel):
    text: str = Field(min_length=1, max_length=4000)


class Chat(BaseModel):
    id: str
    taskId: str
    taskTitle: str
    pilotId: Optional[str] = None
    entrepreneur: ChatParticipant
    developer: ChatParticipant
    myRole: Literal["entrepreneur", "developer"]
    taskStatus: Optional[str] = None
    pilotStatus: Optional[str] = None
    lastMessage: Optional[ChatMessage] = None
    unreadCount: int
    createdAt: datetime


# ---------- work results, developer works, live updates, voice ----------


class Deliverable(BaseModel):
    id: str
    pilotId: str
    kind: Literal["repo", "file"]
    url: Optional[str] = None
    file: Optional[FileInfo] = None
    note: str = ""
    reviewId: Optional[str] = Field(default=None, description="Ревью кода (для репозитория или ZIP): GET /code-reviews/{id}")
    aiStatus: Literal["none", "running", "done", "failed"] = "none"
    aiSummary: Optional[dict] = Field(
        default=None, description="Разбор документа AI: summary, coveragePercent, strengths, gaps (или error)"
    )
    createdAt: datetime


class DeliverableLink(BaseModel):
    repoUrl: str = Field(max_length=500)
    note: Optional[str] = Field(default=None, max_length=4000)


class DeveloperWork(BaseModel):
    pilotId: str
    taskTitle: str
    industry: str
    result: str = Field(description="Цель работы — как заказчик проверял результат")
    status: str
    confirmedEffect: Optional[str] = None
    startedAt: datetime
    closedAt: Optional[datetime] = None
    deliverables: int = 0


class Updates(BaseModel):
    """Small snapshot for polling: when `signature` changes, the client refreshes its lists."""

    signature: str
    notificationsUnread: int
    chatsUnread: int
    lastNotification: Optional[str] = Field(default=None, description="Текст последнего непрочитанного уведомления")


class TranscribeResponse(BaseModel):
    text: str
