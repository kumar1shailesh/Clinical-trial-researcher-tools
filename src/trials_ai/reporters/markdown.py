from __future__ import annotations

from trials_ai.models import CohortSummary, QAResponse, SafetyDigest, Trial


_DISCLAIMER = (
    "_Research workflow assistance only. Not validated for regulatory "
    "submission. Verify against the protocol and the source registry "
    "before any decision._"
)


def to_markdown(payload) -> str:
    if isinstance(payload, list) and payload and isinstance(payload[0], Trial):
        return _trials_md(payload)
    if isinstance(payload, SafetyDigest):
        return _safety_md(payload)
    if isinstance(payload, CohortSummary):
        return _cohort_md(payload)
    if isinstance(payload, QAResponse):
        return _qa_md(payload)
    return "_no renderable payload_"


def _trials_md(trials: list[Trial]) -> str:
    lines = [f"# Trial search — {len(trials)} result(s)", ""]
    for t in trials:
        lines.append(f"## {t.title}")
        lines.append(f"- ID: `{t.trial_id}` | source: `{t.source}` | status: {t.status.value} | phase: {(t.phase.value if t.phase else '—')}")
        if t.conditions:
            lines.append(f"- Conditions: {', '.join(t.conditions)}")
        if t.interventions:
            lines.append(f"- Interventions: {', '.join(t.interventions[:5])}")
        if t.sponsor:
            lines.append(f"- Sponsor: {t.sponsor}")
        if t.url:
            lines.append(f"- [Open]({t.url})")
        lines.append("")
        if t.summary:
            lines.append(t.summary[:500])
            lines.append("")
    lines.append(_DISCLAIMER)
    return "\n".join(lines)


def _cohort_md(c: CohortSummary) -> str:
    lines = [f"# Cohort summary — {c.label}", "",
             f"- n = **{c.n}** (withdrawn: {c.n_withdrawn})",
             f"- age mean ± sd: {c.age_mean} ± {c.age_sd}",
             f"- sex distribution: {c.sex_counts}",
             f"- country distribution: {c.country_counts}",
             "",
             _DISCLAIMER]
    return "\n".join(lines)


def _safety_md(d: SafetyDigest) -> str:
    lines = [f"# Safety digest — {d.period_label}", "",
             f"- Total events: **{d.total_events}**",
             f"- Serious events: **{d.sae_count}**",
             f"- By severity: {d.by_severity}",
             f"- By causality: {d.by_causality}",
             f"- Escalations queued: {len(d.escalations)}",
             ""]
    if d.escalations:
        lines.append("## Escalations")
        for ae in d.escalations:
            tag = "SAE" if ae.serious else f"causality={ae.causality}"
            lines.append(f"- `{ae.ae_id}` subject `{ae.subject_id}` — "
                         f"{ae.verbatim_term} ({ae.severity}, {tag})")
        lines.append("")
    lines.append(_DISCLAIMER)
    return "\n".join(lines)


def _qa_md(q: QAResponse) -> str:
    lines = [f"# Q: {q.question}", "", q.answer, ""]
    if q.citations:
        lines.append("## Citations")
        for c in q.citations:
            tag = f"`{c.source_id} § {c.section_id}`"
            title = f" — {c.section_title}" if c.section_title else ""
            snippet = (c.text or "")[:200]
            lines.append(f"- {tag}{title}: {snippet}…")
    if q.refused:
        lines.append("")
        lines.append(f"_Refusal reason: {q.reason}_")
    lines.append("")
    lines.append(_DISCLAIMER)
    return "\n".join(lines)
