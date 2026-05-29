from __future__ import annotations

import csv
from datetime import date
from pathlib import Path

from trials_ai.config import edc_settings
from trials_ai.models import AdverseEvent, Subject, Visit
from trials_ai.plugins.base import EDCPlugin
from trials_ai.plugins.registry import register_plugin


def _parse_date(s: str | None) -> date | None:
    if not s:
        return None
    for fmt in ("%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y"):
        try:
            from datetime import datetime as _dt
            return _dt.strptime(s.strip(), fmt).date()
        except ValueError:
            continue
    return None


def _i(row: dict, key: str) -> int | None:
    v = row.get(key)
    if v in (None, ""):
        return None
    try:
        return int(float(v))
    except ValueError:
        return None


class CSVEDCPlugin(EDCPlugin):
    """Reads synthetic EDC data from CSV files. Bundled with the demo so the
    platform runs end-to-end without a real EDC vendor."""

    name = "csv"

    def __init__(self) -> None:
        cfg = edc_settings()
        self.subjects_path = Path(cfg.get("subjects_path") or "./data/sample_subjects.csv")
        self.visits_path = Path(cfg.get("visits_path") or "./data/sample_visits.csv")
        self.aes_path = Path(cfg.get("aes_path") or "./data/sample_aes.csv")

    def subjects(self) -> list[Subject]:
        if not self.subjects_path.exists():
            return []
        out: list[Subject] = []
        with self.subjects_path.open(newline="", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                out.append(Subject(
                    subject_id=row["subject_id"],
                    site_id=row.get("site_id") or None,
                    age=_i(row, "age"),
                    sex=row.get("sex") or None,                  # type: ignore[arg-type]
                    race=row.get("race") or None,
                    country=row.get("country") or None,
                    consent_date=_parse_date(row.get("consent_date")),
                    enrollment_date=_parse_date(row.get("enrollment_date")),
                    withdrawn=str(row.get("withdrawn", "")).lower() in {"1", "true", "yes"},
                    withdrawal_reason=row.get("withdrawal_reason") or None,
                ))
        return out

    def visits(self) -> list[Visit]:
        if not self.visits_path.exists():
            return []
        out: list[Visit] = []
        with self.visits_path.open(newline="", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                measurements: dict[str, float | str | None] = {}
                for k, v in row.items():
                    if k in {"visit_id", "subject_id", "visit_name", "visit_date"} or v in (None, ""):
                        continue
                    try:
                        measurements[k] = float(v)
                    except ValueError:
                        measurements[k] = v
                out.append(Visit(
                    visit_id=row["visit_id"],
                    subject_id=row["subject_id"],
                    visit_name=row["visit_name"],
                    visit_date=_parse_date(row.get("visit_date")) or date(2026, 1, 1),
                    measurements=measurements,
                ))
        return out

    def adverse_events(self) -> list[AdverseEvent]:
        if not self.aes_path.exists():
            return []
        out: list[AdverseEvent] = []
        with self.aes_path.open(newline="", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                out.append(AdverseEvent(
                    ae_id=row["ae_id"],
                    subject_id=row["subject_id"],
                    verbatim_term=row["verbatim_term"],
                    start_date=_parse_date(row.get("start_date")) or date(2026, 1, 1),
                    end_date=_parse_date(row.get("end_date")),
                    severity=row.get("severity") or "mild",      # type: ignore[arg-type]
                    causality=row.get("causality") or "unrelated",  # type: ignore[arg-type]
                    serious=str(row.get("serious", "")).lower() in {"1", "true", "yes"},
                    outcome=row.get("outcome") or None,            # type: ignore[arg-type]
                    notes=row.get("notes") or "",
                ))
        return out


register_plugin("edc", "csv", CSVEDCPlugin)
