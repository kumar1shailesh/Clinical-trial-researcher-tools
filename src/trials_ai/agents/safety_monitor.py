from __future__ import annotations

from trials_ai.agents.base import BaseAgent
from trials_ai.config import selected_plugin
from trials_ai.engine import AEEngine
from trials_ai.models import SafetyDigest
from trials_ai.plugins import get_plugin


class SafetyMonitorAgent(BaseAgent):
    name = "safety_monitor"

    def __init__(self, edc_name: str | None = None) -> None:
        super().__init__()
        name = edc_name or selected_plugin("edc") or "csv"
        self.edc = get_plugin("edc", name)
        self.engine = AEEngine()

    def digest(self, *, period_label: str = "current") -> SafetyDigest:
        aes = self.engine.autoflag_sae(self.edc.adverse_events())
        digest = self.engine.digest(aes, period_label=period_label)
        self.audit("safety_digest", {
            "events": digest.total_events,
            "sae_count": digest.sae_count,
            "escalations": len(digest.escalations),
        })
        return digest
