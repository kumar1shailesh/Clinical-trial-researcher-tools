from __future__ import annotations

from datetime import date, datetime
from enum import Enum
from typing import Literal

from pydantic import BaseModel, Field


class Phase(str, Enum):
    EARLY_1 = "early_phase_1"
    P1 = "phase_1"
    P2 = "phase_2"
    P3 = "phase_3"
    P4 = "phase_4"
    NA = "not_applicable"


class TrialStatus(str, Enum):
    NOT_YET_RECRUITING = "not_yet_recruiting"
    RECRUITING = "recruiting"
    ACTIVE = "active_not_recruiting"
    ENROLLING_BY_INVITATION = "enrolling_by_invitation"
    COMPLETED = "completed"
    SUSPENDED = "suspended"
    TERMINATED = "terminated"
    WITHDRAWN = "withdrawn"
    UNKNOWN = "unknown"


class Trial(BaseModel):
    """A clinical trial — subset of the ClinicalTrials.gov schema that's
    useful across registries."""

    trial_id: str                                 # NCT-id or registry-specific
    title: str
    status: TrialStatus = TrialStatus.UNKNOWN
    phase: Phase | None = None
    conditions: list[str] = Field(default_factory=list)
    interventions: list[str] = Field(default_factory=list)
    sponsor: str | None = None
    countries: list[str] = Field(default_factory=list)
    enrollment_target: int | None = None
    enrollment_actual: int | None = None
    start_date: date | None = None
    completion_date: date | None = None
    summary: str = ""
    source: str = "unknown"
    url: str | None = None


class Subject(BaseModel):
    subject_id: str
    site_id: str | None = None
    age: int | None = None
    sex: Literal["M", "F", "U", "UNDIFFERENTIATED"] | None = None
    race: str | None = None
    country: str | None = None
    consent_date: date | None = None
    enrollment_date: date | None = None
    withdrawn: bool = False
    withdrawal_reason: str | None = None


class Visit(BaseModel):
    visit_id: str
    subject_id: str
    visit_name: str
    visit_date: date
    measurements: dict[str, float | str | None] = Field(default_factory=dict)


class AdverseEvent(BaseModel):
    ae_id: str
    subject_id: str
    verbatim_term: str
    start_date: date
    end_date: date | None = None
    severity: Literal["mild", "moderate", "severe"]
    causality: Literal["unrelated", "unlikely", "possible", "probable", "definite"]
    serious: bool = False
    outcome: Literal["recovered", "recovering", "not_recovered", "fatal", "unknown"] | None = None
    notes: str = ""


class EditCheckFinding(BaseModel):
    check_id: str
    severity: Literal["error", "warn"] = "warn"
    form: str
    field: str | None = None
    subject_id: str | None = None
    message: str


class CohortSummary(BaseModel):
    label: str
    n: int = 0
    n_withdrawn: int = 0
    age_mean: float | None = None
    age_sd: float | None = None
    sex_counts: dict[str, int] = Field(default_factory=dict)
    country_counts: dict[str, int] = Field(default_factory=dict)


class SafetyDigest(BaseModel):
    period_label: str
    total_events: int
    by_severity: dict[str, int] = Field(default_factory=dict)
    by_causality: dict[str, int] = Field(default_factory=dict)
    sae_count: int = 0
    escalations: list[AdverseEvent] = Field(default_factory=list)


class Citation(BaseModel):
    source_id: str
    source_title: str
    section_id: str
    section_title: str | None = None
    text: str
    score: float = 0.0


class QAResponse(BaseModel):
    question: str
    answer: str
    citations: list[Citation] = Field(default_factory=list)
    refused: bool = False
    reason: str | None = None
