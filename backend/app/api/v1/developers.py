from typing import Annotated

from fastapi import APIRouter, Body, Response
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.api import examples as EX
from app import models as m
from app.api.deps import Developer, OptionalUser, Session, Sweeps
from app.core import clock
from app.core.errors import not_found
from app.schemas import convert
from app.schemas.models import DeveloperPatch, DeveloperProfile, ExpertiseCategory, Proof, ProofWrite
from app.services import expertise

router = APIRouter()


async def _active_key_ids(session: AsyncSession, developer_id: str) -> list[str]:
    res = await session.execute(
        select(m.Key.id).where(
            m.Key.holder_developer_id == developer_id, m.Key.revoked.is_(False), m.Key.expires_at > clock.now()
        )
    )
    return list(res.scalars())


@router.get("/developers/me", response_model=DeveloperProfile, dependencies=[Sweeps])
async def get_me(profile: Developer, session: Session):
    return convert.developer(profile, await _active_key_ids(session, profile.id))


@router.patch("/developers/me", response_model=DeveloperProfile)
async def patch_me(body: Annotated[DeveloperPatch, Body(openapi_examples=EX.DEVELOPER_PATCH)], profile: Developer, session: Session):
    if body.name is not None:
        profile.name = body.name.strip()
    if body.company is not None:
        profile.company = body.company.strip() or None
    await session.flush()
    return convert.developer(profile, await _active_key_ids(session, profile.id))


@router.get("/developers/me/proofs", response_model=list[Proof])
async def list_proofs(profile: Developer):
    return [convert.proof(p) for p in profile.proofs]


@router.post("/developers/me/proofs", response_model=Proof, status_code=201)
async def add_proof(body: Annotated[ProofWrite, Body(openapi_examples=EX.PROOF)], profile: Developer, session: Session):
    proof = m.Proof(developer_id=profile.id, **body.model_dump())
    session.add(proof)
    await session.flush()
    return convert.proof(proof)


@router.delete("/developers/me/proofs/{id}", status_code=204, response_class=Response)
async def delete_proof(id: str, profile: Developer, session: Session):
    proof = next((p for p in profile.proofs if p.id == id), None)
    if proof is None:
        raise not_found("proof_not_found")
    for cat in profile.categories:
        if id in (cat.evidence_ids or []):
            cat.evidence_ids = [e for e in cat.evidence_ids if e != id]
    profile.proofs.remove(proof)
    await session.flush()
    return Response(status_code=204)


@router.get("/developers/me/categories", response_model=list[ExpertiseCategory])
async def list_categories(profile: Developer):
    return [convert.category(c) for c in profile.categories]


@router.post("/developers/me/expertise/recompute", response_model=list[ExpertiseCategory])
async def recompute(profile: Developer, session: Session):
    cats = await expertise.recompute(session, profile)
    return [convert.category(c) for c in cats]


@router.get("/developers/{id}", response_model=DeveloperProfile, dependencies=[Sweeps])
async def get_public(id: str, session: Session, _: OptionalUser):
    res = await session.execute(
        select(m.DeveloperProfile)
        .where(m.DeveloperProfile.id == id)
        .options(selectinload(m.DeveloperProfile.proofs), selectinload(m.DeveloperProfile.categories))
    )
    profile = res.scalars().first()
    if profile is None:
        raise not_found("developer_not_found")
    return convert.developer(profile, await _active_key_ids(session, profile.id))
