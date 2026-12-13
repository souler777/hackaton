"""ORM → API schema mapping (snake_case columns → camelCase contract fields)."""

from app import models as m
from app.schemas import models as s


def user(u: m.User, developer_id: str | None = None) -> s.User:
    return s.User(
        id=u.id,
        email=u.email,
        role=u.role,
        workFormat=u.work_format,
        companyVerified=u.company_verified,
        displayName=u.display_name,
        developerId=developer_id,
        companyName=u.company_name,
        phone=u.phone,
    )


def task(t: m.Task) -> s.Task:
    return s.Task(
        id=t.id,
        title=t.title,
        industry=t.industry,
        pain=t.pain,
        constraints=t.constraints,
        expectedResult=t.expected_result,
        kpi=t.kpi,
        budget=t.budget,
        status=t.status,
        aiFlags=list(t.ai_flags or []),
        unrealistic=t.unrealistic,
        publishedForced=bool(t.published_forced),
        entrepreneurId=t.entrepreneur_id,
        painId=t.pain_id,
        publishedAt=t.published_at,
        expiresAt=t.expires_at,
        editCount=t.edit_count,
        frozen=t.frozen,
        frozenReason=t.frozen_reason,
        lastQuestionAt=t.last_question_at,
        lastAnswerAt=t.last_answer_at,
    )


def proof(p: m.Proof) -> s.Proof:
    return s.Proof(id=p.id, developerId=p.developer_id, kind=p.kind, title=p.title, url=p.url, note=p.note)


def category(c: m.ExpertiseCategory) -> s.ExpertiseCategory:
    return s.ExpertiseCategory(
        id=c.id,
        name=c.name,
        score=round(c.score, 1),
        verdict=c.verdict,
        evidenceIds=list(c.evidence_ids or []),
        aiRationale=c.ai_rationale,
    )


def developer(d: m.DeveloperProfile, active_key_ids: list[str]) -> s.DeveloperProfile:
    return s.DeveloperProfile(
        id=d.id,
        userId=d.user_id,
        name=d.name,
        company=d.company,
        categories=[category(c) for c in d.categories],
        proofIds=[p.id for p in d.proofs],
        activeKeyIds=active_key_ids,
    )


def role_swap(r: m.RoleSwap) -> s.RoleSwap:
    return s.RoleSwap(
        id=r.id,
        taskId=r.task_id,
        developerId=r.developer_id,
        entrepreneurId=r.entrepreneur_id,
        status=r.status,
        entrepreneurAnswers=r.entrepreneur_answers,
        developerAnswers=r.developer_answers,
    )


def pilot(p: m.Pilot) -> s.Pilot:
    return s.Pilot(id=p.id, taskId=p.task_id, developerId=p.developer_id, kpi=p.kpi, status=p.status, mentorId=p.mentor_id)


def key(k: m.Key) -> s.Key:
    return s.Key(
        id=k.id,
        painId=k.pain_id,
        painLabel=k.pain_label,
        industry=k.industry,
        holderDeveloperId=k.holder_developer_id,
        grantedAt=k.granted_at,
        expiresAt=k.expires_at,
        daysLeft=k.days_left,
        confirmedEffect=k.confirmed_effect,
        revoked=k.revoked,
        lastOrderTouchAt=k.last_order_touch_at,
    )


def notification(n: m.Notification) -> s.Notification:
    return s.Notification(id=n.id, type=n.type, text=n.text, read=n.read, createdAt=n.created_at)


def code_review(r: m.CodeReview, with_report: bool = True) -> s.CodeReview:
    return s.CodeReview(
        id=r.id,
        developerId=r.developer_id,
        proofId=r.proof_id,
        source=r.source,
        repoUrl=r.repo_url,
        name=r.name,
        commit=r.commit_sha,
        status=r.status,
        purpose=r.purpose or "profile",
        pilotId=r.pilot_id,
        stage=r.stage,
        progress=r.progress,
        errorCode=r.error_code,
        error=r.error,
        overallScore=r.overall_score,
        level=r.level,
        report=r.report if with_report else None,
        createdAt=r.created_at,
        finishedAt=r.finished_at,
    )


def deliverable(d: m.Deliverable, f: m.StoredFile | None) -> s.Deliverable:
    from app.services.files import out

    return s.Deliverable(
        id=d.id,
        pilotId=d.pilot_id,
        kind=d.kind,
        url=d.url,
        file=out(f),
        note=d.note or "",
        reviewId=d.review_id,
        aiStatus=d.ai_status,
        aiSummary=d.ai_summary,
        createdAt=d.created_at,
    )
