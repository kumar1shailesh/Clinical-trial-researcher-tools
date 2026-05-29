from __future__ import annotations

from datetime import date

from trials_ai.models import AdverseEvent, Subject, Visit
from trials_ai.plugins.base import EDCPlugin
from trials_ai.plugins.registry import register_plugin


class MockEDCPlugin(EDCPlugin):
    """In-memory synthetic EDC — handy when running tests without the CSVs."""

    name = "mock"

    def subjects(self) -> list[Subject]:
        return [
            Subject(subject_id="S-001", site_id="01", age=42, sex="M",  country="IN",
                    consent_date=date(2026, 1, 5), enrollment_date=date(2026, 1, 8)),
            Subject(subject_id="S-002", site_id="01", age=35, sex="F",  country="IN",
                    consent_date=date(2026, 1, 7), enrollment_date=date(2026, 1, 10)),
        ]

    def visits(self) -> list[Visit]:
        return [
            Visit(visit_id="V-1", subject_id="S-001", visit_name="Baseline",
                  visit_date=date(2026, 1, 8), measurements={"HR": 72, "SYSBP": 120, "DIABP": 80}),
        ]

    def adverse_events(self) -> list[AdverseEvent]:
        return [
            AdverseEvent(ae_id="AE-1", subject_id="S-001", verbatim_term="headache",
                         start_date=date(2026, 1, 10), severity="mild",
                         causality="possible", serious=False, outcome="recovered"),
        ]


register_plugin("edc", "mock", MockEDCPlugin)
