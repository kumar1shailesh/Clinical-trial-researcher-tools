from __future__ import annotations

from trials_ai.plugins.base import LLMPlugin
from trials_ai.plugins.registry import register_plugin


class MockLLMPlugin(LLMPlugin):
    """Deterministic LLM for tests + offline demos.

    When the prompt contains "Context:" + "Question:" (the citation-enforced
    QA path), this echoes the first cited sentence so the overlap gate passes
    and the test suite stays deterministic."""

    name = "mock"

    def generate(self, prompt: str, system: str | None = None) -> str:
        if "Context:" in prompt and "Question:" in prompt:
            ctx_start = prompt.find("Context:") + len("Context:")
            ctx_end = prompt.find("Question:")
            context = prompt[ctx_start:ctx_end].strip()
            first_sentence = context.split(".")[0]
            return f"Per the cited sections: {first_sentence}."
        first = next((ln.strip() for ln in prompt.splitlines() if ln.strip()), "(empty)")
        return f"[mock-llm] {first[:140]}"


register_plugin("llm", "mock", MockLLMPlugin)
