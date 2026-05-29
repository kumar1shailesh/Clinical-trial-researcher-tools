from __future__ import annotations

from trials_ai.agents.base import BaseAgent
from trials_ai.config import selected_plugin
from trials_ai.engine import AnalysisEngine
from trials_ai.models import CohortSummary
from trials_ai.plugins import get_plugin


class BiostatisticianAgent(BaseAgent):
    name = "biostatistician"

    def __init__(self, edc_name: str | None = None) -> None:
        super().__init__()
        name = edc_name or selected_plugin("edc") or "csv"
        self.edc = get_plugin("edc", name)
        self.engine = AnalysisEngine()

    def cohort_summary(self) -> CohortSummary:
        out = self.engine.summarise(self.edc.subjects(), label="full_cohort")
        self.audit("cohort_summary", {
            "n": out.n, "n_withdrawn": out.n_withdrawn, "age_mean": out.age_mean,
        })
        return out

    def split_by_sex(self) -> list[CohortSummary]:
        out = self.engine.compare_cohorts(self.edc.subjects(), "sex")
        self.audit("cohort_split", {"groups": len(out), "by": "sex"})
        return out
