from __future__ import annotations

from trials_ai.models import Citation
from trials_ai.plugins.base import CitationPlugin
from trials_ai.plugins.registry import register_plugin


class MockCitationPlugin(CitationPlugin):
    """Always returns no citations — used to exercise the refusal path."""

    name = "mock"

    def search(self, question: str, top_k: int = 5) -> list[Citation]:
        return []


register_plugin("citation", "mock", MockCitationPlugin)
