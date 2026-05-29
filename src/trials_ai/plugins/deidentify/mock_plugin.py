from __future__ import annotations

from trials_ai.plugins.base import DeidentifyPlugin
from trials_ai.plugins.registry import register_plugin


class MockDeidentifyPlugin(DeidentifyPlugin):
    """Passthrough — DO NOT use in production. Exists so unit tests can
    inject a known no-op."""

    name = "mock"

    def redact_text(self, text: str) -> str:
        return text


register_plugin("deidentify", "mock", MockDeidentifyPlugin)
