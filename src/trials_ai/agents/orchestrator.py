from __future__ import annotations

from trials_ai.agents.base import BaseAgent
from trials_ai.agents.biostatistician import BiostatisticianAgent
from trials_ai.agents.data_manager import DataManagerAgent
from trials_ai.agents.regulatory_qa import RegulatoryQAAgent
from trials_ai.agents.safety_monitor import SafetyMonitorAgent
from trials_ai.agents.trial_finder import TrialFinderAgent
from trials_ai.config import allow_live_registries, selected_plugin


class Orchestrator(BaseAgent):
    """Composes every agent into one entrypoint and wires the configured
    plugins. Live registries are auto-bypassed when
    `ALLOW_LIVE_REGISTRIES=false` — useful for air-gapped CI."""

    name = "orchestrator"

    def __init__(self) -> None:
        super().__init__()
        registry_name = selected_plugin("registry_search") or "mock"
        if not allow_live_registries() and registry_name != "mock":
            registry_name = "mock"
        self.trial_finder = TrialFinderAgent(plugin_name=registry_name)
        self.data_manager = DataManagerAgent()
        self.safety_monitor = SafetyMonitorAgent()
        self.biostatistician = BiostatisticianAgent()
        self.regulatory_qa = RegulatoryQAAgent()

    def overview(self) -> dict:
        """One-shot status: cohort summary + safety digest + edit-check pass/fail."""
        ck = self.data_manager.validate()
        digest = self.safety_monitor.digest(period_label="overview")
        cohort = self.biostatistician.cohort_summary()
        return {
            "counts": ck["counts"],
            "edit_check_findings": ck["findings"],
            "safety_digest": digest.model_dump(),
            "cohort": cohort.model_dump(),
        }
