from __future__ import annotations

from collections import Counter

from trials_ai.config import load_adverse_event_policy
from trials_ai.models import AdverseEvent, SafetyDigest


_CAUSALITY_ORDER = ["unrelated", "unlikely", "possible", "probable", "definite"]


class AEEngine:
    """Adverse-event safety summarisation and auto-escalation."""

    def __init__(self) -> None:
        self._policy = load_adverse_event_policy()
        self._auto_terms = [t.lower() for t in (self._policy.get("auto_sae_terms") or [])]
        esc = self._policy.get("escalate_when") or {}
        self._escalate_on_sae = bool(esc.get("any_sae", True))
        self._causality_threshold = str(esc.get("causality_at_or_above") or "probable").lower()

    def autoflag_sae(self, aes: list[AdverseEvent]) -> list[AdverseEvent]:
        """Set `serious=True` on any AE whose verbatim term matches the
        auto-SAE list. Returns the same list (mutating in place is fine for
        a non-persistent in-memory cohort)."""
        for ae in aes:
            term = (ae.verbatim_term or "").lower()
            if any(t in term for t in self._auto_terms):
                ae.serious = True
                if ae.outcome is None:
                    ae.outcome = "unknown"
        return aes

    def digest(self, aes: list[AdverseEvent], *, period_label: str = "current") -> SafetyDigest:
        by_sev = Counter(a.severity for a in aes)
        by_caus = Counter(a.causality for a in aes)
        sae_count = sum(1 for a in aes if a.serious)
        threshold_idx = _CAUSALITY_ORDER.index(self._causality_threshold)

        escalations: list[AdverseEvent] = []
        for ae in aes:
            if self._escalate_on_sae and ae.serious:
                escalations.append(ae)
                continue
            try:
                idx = _CAUSALITY_ORDER.index(ae.causality)
            except ValueError:
                continue
            if idx >= threshold_idx:
                escalations.append(ae)

        return SafetyDigest(
            period_label=period_label,
            total_events=len(aes),
            by_severity=dict(by_sev),
            by_causality=dict(by_caus),
            sae_count=sae_count,
            escalations=escalations,
        )
