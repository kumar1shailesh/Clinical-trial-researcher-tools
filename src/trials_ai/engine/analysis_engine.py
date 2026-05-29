from __future__ import annotations

import statistics
from collections import Counter

from trials_ai.models import CohortSummary, Subject


class AnalysisEngine:
    """Cohort-level descriptive statistics. Stateless — feed it a list of
    Subjects and it returns a summary."""

    def summarise(self, subjects: list[Subject], *, label: str = "cohort") -> CohortSummary:
        n = len(subjects)
        if n == 0:
            return CohortSummary(label=label)
        ages = [s.age for s in subjects if isinstance(s.age, int)]
        age_mean = round(statistics.mean(ages), 2) if ages else None
        age_sd = round(statistics.pstdev(ages), 2) if len(ages) > 1 else None
        sex_counts = dict(Counter(s.sex for s in subjects if s.sex))
        country_counts = dict(Counter(s.country for s in subjects if s.country))
        n_withdrawn = sum(1 for s in subjects if s.withdrawn)
        return CohortSummary(
            label=label,
            n=n,
            n_withdrawn=n_withdrawn,
            age_mean=age_mean,
            age_sd=age_sd,
            sex_counts=sex_counts,
            country_counts=country_counts,
        )

    def split_by(self, subjects: list[Subject], attr: str) -> dict[str, list[Subject]]:
        out: dict[str, list[Subject]] = {}
        for s in subjects:
            key = str(getattr(s, attr, "?") or "?")
            out.setdefault(key, []).append(s)
        return out

    def compare_cohorts(self, subjects: list[Subject], attr: str) -> list[CohortSummary]:
        return [self.summarise(grp, label=f"{attr}={key}") for key, grp in self.split_by(subjects, attr).items()]
