from __future__ import annotations

from trials_ai.agents.base import BaseAgent
from trials_ai.config import selected_plugin
from trials_ai.engine import EDCEngine
from trials_ai.models import EditCheckFinding
from trials_ai.plugins import get_plugin


class DataManagerAgent(BaseAgent):
    """Loads subjects / visits / AEs from the EDC plugin and runs edit
    checks."""

    name = "data_manager"

    def __init__(self, edc_name: str | None = None) -> None:
        super().__init__()
        name = edc_name or selected_plugin("edc") or "csv"
        self.edc = get_plugin("edc", name)
        self.engine = EDCEngine()

    def validate(self) -> dict:
        subjects = self.edc.subjects()
        visits = self.edc.visits()
        aes = self.edc.adverse_events()
        findings = self.engine.check_all(subjects, visits, aes)
        self.audit("edit_checks_run", {
            "subjects": len(subjects), "visits": len(visits), "aes": len(aes),
            "findings": len(findings),
            "errors": sum(1 for f in findings if f.severity == "error"),
        })
        return {
            "counts": {"subjects": len(subjects), "visits": len(visits), "aes": len(aes)},
            "findings": [f.model_dump() for f in findings],
        }
