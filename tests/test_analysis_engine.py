from __future__ import annotations

from trials_ai.agents import Orchestrator


def test_cohort_summary_basic():
    c = Orchestrator().biostatistician.cohort_summary()
    assert c.n >= 5
    assert c.age_mean is not None
    assert sum(c.sex_counts.values()) >= c.n - c.n_withdrawn   # sex may be missing


def test_split_by_sex_returns_groups():
    groups = Orchestrator().biostatistician.split_by_sex()
    assert len(groups) >= 2
    assert all(g.n > 0 for g in groups)
