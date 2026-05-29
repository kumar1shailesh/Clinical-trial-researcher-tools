from __future__ import annotations

from trials_ai.models import Trial


class TrialSearchEngine:
    """Thin wrapper over a registry-search plugin. Exists so the agent
    layer is identical regardless of which registry we hit (clinicaltrials.gov,
    EU CTR, mock)."""

    def __init__(self, plugin) -> None:
        self.plugin = plugin

    def find(self, query: str, *, status: str | None = None, limit: int = 10) -> list[Trial]:
        return self.plugin.search(query, status=status, limit=limit)
