from __future__ import annotations

from datetime import date

from trials_ai.engine import AEEngine
from trials_ai.models import AdverseEvent


def _ae(verbatim: str, severity: str = "moderate", causality: str = "possible",
        serious: bool = False, outcome: str | None = None) -> AdverseEvent:
    return AdverseEvent(
        ae_id=f"AE-{verbatim}", subject_id="S-1", verbatim_term=verbatim,
        start_date=date(2026, 1, 1), severity=severity, causality=causality,
        serious=serious, outcome=outcome,                    # type: ignore[arg-type]
    )


def test_autoflag_sae_promotes_known_terms():
    eng = AEEngine()
    aes = [_ae("anaphylaxis"), _ae("headache", severity="mild")]
    eng.autoflag_sae(aes)
    assert aes[0].serious is True
    assert aes[1].serious is False


def test_digest_counts_and_escalations():
    eng = AEEngine()
    aes = [
        _ae("anaphylaxis", serious=True, outcome="recovering"),
        _ae("nausea", severity="mild", causality="unlikely"),
        _ae("fatigue", severity="moderate", causality="probable"),
    ]
    d = eng.digest(aes, period_label="t")
    assert d.total_events == 3
    assert d.sae_count == 1
    # SAE + probable causality both must escalate
    assert len(d.escalations) >= 2
