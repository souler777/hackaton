"""Minimal Bitrix24 webhook client: creates a lead and assigns the responsible manager.

Uses only the standard library, so the service has no extra HTTP dependency.
The webhook URL comes from BITRIX_WEBHOOK_URL; without it the client is a no-op (dry run).
"""

from __future__ import annotations

import json
import logging
import os
import urllib.error
import urllib.request

from app.models import Lead

log = logging.getLogger(__name__)

# Bitrix24 user ids of managers; in production this mapping lives in the CRM settings.
MANAGER_IDS: dict[str, int] = {
    "ivanova": 11,
    "petrov": 12,
    "sidorov": 21,
    "kuznetsova": 22,
    "orlov": 23,
    "smirnova": 31,
    "fedorova": 41,
    "volkov": 51,
    "egorova": 52,
    "duty": 1,
}


class BitrixError(RuntimeError):
    pass


class BitrixClient:
    def __init__(self, webhook_url: str | None = None, timeout: float = 5.0):
        self.webhook_url = (webhook_url or os.getenv("BITRIX_WEBHOOK_URL") or "").rstrip("/")
        self.timeout = timeout

    @property
    def enabled(self) -> bool:
        return bool(self.webhook_url)

    def lead_payload(self, lead: Lead) -> dict:
        return {
            "fields": {
                "TITLE": f"[{lead.classification.department.value}] {lead.text[:60]}",
                "NAME": lead.client_name or "",
                "COMMENTS": lead.text,
                "SOURCE_ID": lead.channel.value.upper(),
                "ASSIGNED_BY_ID": MANAGER_IDS.get(lead.assignee, MANAGER_IDS["duty"]),
            }
        }

    def create_lead(self, lead: Lead) -> int | None:
        """Returns the Bitrix24 lead id, or None in dry-run mode."""
        payload = self.lead_payload(lead)
        if not self.enabled:
            log.info("bitrix dry run: %s", payload["fields"]["TITLE"])
            return None
        request = urllib.request.Request(
            f"{self.webhook_url}/crm.lead.add.json",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                body = json.loads(response.read().decode("utf-8"))
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            raise BitrixError(f"Bitrix24 is unavailable: {exc}") from exc
        if "error" in body:
            raise BitrixError(body.get("error_description") or body["error"])
        return int(body["result"])
