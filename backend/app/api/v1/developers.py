from fastapi import APIRouter, HTTPException
from uuid import uuid4

from app.schemas.models import DeveloperProfile, ExpertiseCategory, Proof, ProofWrite

router = APIRouter()
_PROFILE = DeveloperProfile(
    id="dev-1",
    userId="u-stub",
    name="Stub Developer",
    categories=[],
    proofIds=[],
    activeKeyIds=[],
)
_PROOFS: dict[str, Proof] = {}


@router.get("/developers/me", response_model=DeveloperProfile)
def me():
    return _PROFILE


@router.patch("/developers/me", response_model=DeveloperProfile)
def patch_me(body: dict):
    global _PROFILE
    _PROFILE = _PROFILE.model_copy(update={k: v for k, v in body.items() if k in ("name", "company")})
    return _PROFILE


@router.get("/developers/{id}", response_model=DeveloperProfile)
def public_profile(id: str):
    if id != _PROFILE.id:
        raise HTTPException(404, detail="not_found")
    return _PROFILE


@router.get("/developers/me/proofs", response_model=list[Proof])
def list_proofs():
    return list(_PROOFS.values())


@router.post("/developers/me/proofs", response_model=Proof, status_code=201)
def add_proof(body: ProofWrite):
    pid = str(uuid4())
    proof = Proof(id=pid, developerId=_PROFILE.id, **body.model_dump())
    _PROOFS[pid] = proof
    _PROFILE.proofIds.append(pid)
    return proof


@router.delete("/developers/me/proofs/{id}", status_code=204)
def delete_proof(id: str):
    _PROOFS.pop(id, None)
    if id in _PROFILE.proofIds:
        _PROFILE.proofIds.remove(id)


@router.get("/developers/me/categories", response_model=list[ExpertiseCategory])
def categories():
    return _PROFILE.categories


@router.post("/developers/me/expertise/recompute", response_model=list[ExpertiseCategory])
def recompute():
    cat = ExpertiseCategory(
        id="cat-general",
        name="general-ai",
        score=40,
        verdict="partial",
        evidenceIds=list(_PROOFS.keys()),
        aiRationale="Stub AI verdict from uploaded proofs",
    )
    _PROFILE.categories = [cat]
    return _PROFILE.categories
