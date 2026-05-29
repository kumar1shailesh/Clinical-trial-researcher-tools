from __future__ import annotations

from collections import Counter

from trials_ai.config import load_crf_templates, load_edit_checks
from trials_ai.models import AdverseEvent, EditCheckFinding, Subject, Visit


def _range_check(value, params: dict) -> bool:
    if value is None:
        return True
    try:
        v = float(value)
    except (TypeError, ValueError):
        return True
    lo = params.get("min")
    hi = params.get("max")
    if lo is not None and v < float(lo):
        return False
    if hi is not None and v > float(hi):
        return False
    return True


class EDCEngine:
    """Validates collected EDC data against CRF templates + edit checks.

    The engine never mutates source data — it returns a list of findings
    that the Data Manager agent then logs / surfaces."""

    def __init__(self) -> None:
        self._forms = (load_crf_templates() or {}).get("forms") or []
        self._checks = load_edit_checks()

    def _form_field(self, form_id: str, field_name: str) -> dict | None:
        for f in self._forms:
            if f.get("id") == form_id:
                for fd in f.get("fields") or []:
                    if fd.get("name") == field_name:
                        return fd
        return None

    # ─────────────────────────── subject-level checks ──────────────────────
    def check_subjects(self, subjects: list[Subject]) -> list[EditCheckFinding]:
        findings: list[EditCheckFinding] = []
        seen_ids = Counter(s.subject_id for s in subjects)
        for sid, n in seen_ids.items():
            if n > 1:
                findings.append(EditCheckFinding(
                    check_id="EC002", severity="error", form="DM", field="SUBJID",
                    subject_id=sid,
                    message=f"SUBJID '{sid}' is duplicated {n} times",
                ))

        age_field = self._form_field("DM", "AGE") or {}
        age_range = {"min": age_field.get("min"), "max": age_field.get("max")}
        for s in subjects:
            if s.age is None:
                continue
            if not _range_check(s.age, age_range):
                findings.append(EditCheckFinding(
                    check_id="EC001", severity="error", form="DM", field="AGE",
                    subject_id=s.subject_id,
                    message=f"AGE={s.age} outside {age_range['min']}-{age_range['max']}",
                ))
        return findings

    # ───────────────────────────── visit checks ────────────────────────────
    def check_visits(self, visits: list[Visit]) -> list[EditCheckFinding]:
        findings: list[EditCheckFinding] = []
        hr_field = self._form_field("VS", "HR") or {}
        hr_range = {"min": hr_field.get("min"), "max": hr_field.get("max")}
        for v in visits:
            m = v.measurements or {}
            if not _range_check(m.get("HR"), hr_range):
                findings.append(EditCheckFinding(
                    check_id="EC006", severity="error", form="VS", field="HR",
                    subject_id=v.subject_id,
                    message=f"HR={m.get('HR')} outside physiological range",
                ))
            sys_v = m.get("SYSBP")
            dia_v = m.get("DIABP")
            if isinstance(sys_v, (int, float)) and isinstance(dia_v, (int, float)) and sys_v <= dia_v:
                findings.append(EditCheckFinding(
                    check_id="EC005", severity="error", form="VS",
                    subject_id=v.subject_id,
                    message=f"SYSBP ({sys_v}) <= DIABP ({dia_v})",
                ))
        return findings

    # ─────────────────────────────── AE checks ─────────────────────────────
    def check_aes(self, subjects: list[Subject], aes: list[AdverseEvent]) -> list[EditCheckFinding]:
        findings: list[EditCheckFinding] = []
        consent_by_id = {s.subject_id: s.consent_date for s in subjects}
        for ae in aes:
            consent_dt = consent_by_id.get(ae.subject_id)
            if consent_dt and ae.start_date < consent_dt:
                findings.append(EditCheckFinding(
                    check_id="EC003", severity="warn", form="AE",
                    subject_id=ae.subject_id,
                    message=f"AE start {ae.start_date} before consent {consent_dt}",
                ))
            if ae.serious and ae.outcome is None:
                findings.append(EditCheckFinding(
                    check_id="EC004", severity="error", form="AE", field="AEOUT",
                    subject_id=ae.subject_id,
                    message="Serious AE missing required outcome",
                ))
        return findings

    def check_all(
        self,
        subjects: list[Subject],
        visits: list[Visit],
        aes: list[AdverseEvent],
    ) -> list[EditCheckFinding]:
        out: list[EditCheckFinding] = []
        out.extend(self.check_subjects(subjects))
        out.extend(self.check_visits(visits))
        out.extend(self.check_aes(subjects, aes))
        return out
