from __future__ import annotations

from trials_ai.agents import Orchestrator


def test_validation_catches_seeded_findings():
    out = Orchestrator().data_manager.validate()
    findings = out["findings"]
    check_ids = {f["check_id"] for f in findings}

    # Sample data deliberately includes:
    #   - duplicate SUBJID S-008 → EC002
    #   - AGE 150 for S-007  → EC001
    #   - V-1005 HR=300 (out of range) → EC006
    #   - V-1008 SYSBP 75 <= DIABP 80 → EC005
    #   - AE-6 pre-consent onset → EC003 (warn)
    #   - AE-7 serious heuristic without outcome → EC004
    assert "EC001" in check_ids
    assert "EC002" in check_ids
    assert "EC003" in check_ids
    assert "EC005" in check_ids
    assert "EC006" in check_ids


def test_counts_reflect_csv():
    out = Orchestrator().data_manager.validate()
    counts = out["counts"]
    assert counts["subjects"] >= 5
    assert counts["visits"] >= 5
    assert counts["aes"] >= 5
