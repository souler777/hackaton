"""HTTP API of the lead router."""

from __future__ import annotations

import logging
from datetime import datetime, timezone

from fastapi import FastAPI, HTTPException

from app.bitrix import BitrixClient, BitrixError
from app.classifier import classify
from app.models import Lead, LeadIn, Stats
from app.router import DEFAULT_TEAMS, Router
from app.storage import LeadNotFound, LeadStore

log = logging.getLogger("lead_router")


def create_app(router: Router | None = None, store: LeadStore | None = None, bitrix: BitrixClient | None = None) -> FastAPI:
    app = FastAPI(title="Lead Router", version="1.2.0")
    app.state.router = router or Router(DEFAULT_TEAMS)
    app.state.store = store or LeadStore()
    app.state.bitrix = bitrix or BitrixClient()

    @app.get("/health")
    def health() -> dict:
        return {"status": "ok", "bitrix": app.state.bitrix.enabled}

    @app.post("/leads", response_model=Lead, status_code=201)
    def receive(lead_in: LeadIn) -> Lead:
        received_at = datetime.now(timezone.utc)
        result = classify(lead_in.text)
        assignee = app.state.router.assign(result.department, result.confidence)
        lead = Lead(
            id=LeadStore.new_id(),
            channel=lead_in.channel,
            text=lead_in.text,
            client_name=lead_in.client_name,
            client_contact=lead_in.client_contact,
            classification=result,
            assignee=assignee,
            received_at=received_at,
            sla_deadline=Router.sla_deadline(received_at, result.priority),
        )
        app.state.store.add(lead)
        try:
            app.state.bitrix.create_lead(lead)
        except BitrixError:
            # The lead is already routed and stored; CRM sync is retried by the operator.
            log.exception("bitrix sync failed for %s", lead.id)
        return lead

    @app.get("/leads", response_model=list[Lead])
    def list_leads() -> list[Lead]:
        return app.state.store.all()

    @app.post("/leads/{lead_id}/answered", response_model=Lead)
    def answered(lead_id: str) -> Lead:
        try:
            return app.state.store.mark_answered(lead_id)
        except LeadNotFound:
            raise HTTPException(status_code=404, detail="lead not found") from None

    @app.get("/stats", response_model=Stats)
    def stats() -> Stats:
        return app.state.store.stats()

    return app


app = create_app()
