from __future__ import annotations

from trials_ai.agents.base import BaseAgent
from trials_ai.config import selected_plugin
from trials_ai.engine import TrialSearchEngine
from trials_ai.models import Trial
from trials_ai.plugins import get_plugin


class TrialFinderAgent(BaseAgent):
    name = "trial_finder"

    def __init__(self, plugin_name: str | None = None) -> None:
        super().__init__()
        name = plugin_name or selected_plugin("registry_search") or "mock"
        self.plugin = get_plugin("registry_search", name)
        self.engine = TrialSearchEngine(self.plugin)

    def find(self, query: str, *, status: str | None = None, limit: int = 10) -> list[Trial]:
        trials = self.engine.find(query, status=status, limit=limit)
        self.audit("trial_search", {"query": query, "status": status, "n": len(trials)})
        return trials
