from __future__ import annotations

from trials_ai.agents.base import BaseAgent
from trials_ai.config import selected_plugin
from trials_ai.engine import QAEngine
from trials_ai.models import QAResponse
from trials_ai.plugins import get_plugin


class RegulatoryQAAgent(BaseAgent):
    """Citation-enforced QA over the ICH-GCP / CDISC / FDA / EMA corpus."""

    name = "regulatory_qa"

    def __init__(self) -> None:
        super().__init__()
        llm_name = selected_plugin("llm") or "mock"
        citation_name = selected_plugin("citation") or "local_corpus"
        self.llm = get_plugin("llm", llm_name)
        self.citation = get_plugin("citation", citation_name)
        self.engine = QAEngine(citation_plugin=self.citation, llm_plugin=self.llm)

    def ask(self, question: str) -> QAResponse:
        resp = self.engine.ask(question)
        self.audit("qa", {
            "question": question[:200],
            "refused": resp.refused, "reason": resp.reason,
            "citation_count": len(resp.citations),
        })
        return resp
