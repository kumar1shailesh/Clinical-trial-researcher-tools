from __future__ import annotations

from datetime import date

from trials_ai.config import allow_live_registries
from trials_ai.models import Phase, Trial, TrialStatus
from trials_ai.plugins.base import RegistrySearchPlugin
from trials_ai.plugins.registry import register_plugin

API_URL = "https://clinicaltrials.gov/api/v2/studies"


_PHASE_MAP = {
    "EARLY_PHASE1": Phase.EARLY_1, "EARLY PHASE 1": Phase.EARLY_1,
    "PHASE1": Phase.P1, "PHASE 1": Phase.P1,
    "PHASE2": Phase.P2, "PHASE 2": Phase.P2,
    "PHASE3": Phase.P3, "PHASE 3": Phase.P3,
    "PHASE4": Phase.P4, "PHASE 4": Phase.P4,
    "NA": Phase.NA, "N/A": Phase.NA,
}

_STATUS_MAP = {
    "NOT_YET_RECRUITING": TrialStatus.NOT_YET_RECRUITING,
    "RECRUITING": TrialStatus.RECRUITING,
    "ACTIVE_NOT_RECRUITING": TrialStatus.ACTIVE,
    "ENROLLING_BY_INVITATION": TrialStatus.ENROLLING_BY_INVITATION,
    "COMPLETED": TrialStatus.COMPLETED,
    "SUSPENDED": TrialStatus.SUSPENDED,
    "TERMINATED": TrialStatus.TERMINATED,
    "WITHDRAWN": TrialStatus.WITHDRAWN,
    "UNKNOWN": TrialStatus.UNKNOWN,
}


def _parse_date(s: str | None) -> date | None:
    if not s:
        return None
    for fmt in ("%Y-%m-%d", "%Y-%m", "%Y"):
        try:
            from datetime import datetime as _dt
            return _dt.strptime(s, fmt).date()
        except ValueError:
            continue
    return None


def _study_to_trial(study: dict) -> Trial:
    proto = study.get("protocolSection") or {}
    ident = proto.get("identificationModule") or {}
    status = proto.get("statusModule") or {}
    design = proto.get("designModule") or {}
    sponsor = proto.get("sponsorCollaboratorsModule") or {}
    conditions = (proto.get("conditionsModule") or {}).get("conditions") or []
    interventions = [
        i.get("name") or "" for i in
        (proto.get("armsInterventionsModule") or {}).get("interventions") or []
    ]
    contacts = proto.get("contactsLocationsModule") or {}
    countries = sorted({
        (loc or {}).get("country") for loc in (contacts.get("locations") or []) if loc
    } - {None})

    nct_id = ident.get("nctId") or ""
    phases = design.get("phases") or []
    phase = _PHASE_MAP.get((phases[0] if phases else "").upper().replace(" ", "")) if phases else None
    enrollment = (design.get("enrollmentInfo") or {})
    target = enrollment.get("count") if enrollment.get("type") == "ESTIMATED" else None
    actual = enrollment.get("count") if enrollment.get("type") == "ACTUAL" else None

    raw_status = (status.get("overallStatus") or "UNKNOWN").upper()
    trial_status = _STATUS_MAP.get(raw_status, TrialStatus.UNKNOWN)

    return Trial(
        trial_id=nct_id,
        title=str(ident.get("briefTitle") or ident.get("officialTitle") or ""),
        status=trial_status,
        phase=phase,
        conditions=[str(c) for c in conditions if c],
        interventions=[str(i) for i in interventions if i],
        sponsor=(sponsor.get("leadSponsor") or {}).get("name"),
        countries=[str(c) for c in countries if c],
        enrollment_target=target,
        enrollment_actual=actual,
        start_date=_parse_date((status.get("startDateStruct") or {}).get("date")),
        completion_date=_parse_date((status.get("completionDateStruct") or {}).get("date")),
        summary=str((proto.get("descriptionModule") or {}).get("briefSummary") or "")[:1000],
        source="clinicaltrials.gov",
        url=f"https://clinicaltrials.gov/study/{nct_id}" if nct_id else None,
    )


class ClinicalTrialsGovPlugin(RegistrySearchPlugin):
    """Live trial discovery via the official ClinicalTrials.gov v2 API.

    Free, no key, no rate limit for moderate use. Set
    `ALLOW_LIVE_REGISTRIES=false` (env) to force the engine to use the mock
    plugin instead — useful for offline CI."""

    name = "clinicaltrials_gov"

    def search(self, query: str, *, status: str | None = None,
               limit: int = 10) -> list[Trial]:
        if not allow_live_registries():
            return []
        import httpx

        params = {
            "query.term": query,
            "pageSize": min(int(limit), 100),
            "format": "json",
        }
        if status:
            params["filter.overallStatus"] = status.upper().replace(" ", "_")
        try:
            r = httpx.get(API_URL, params=params, timeout=30.0)
            r.raise_for_status()
            payload = r.json() or {}
        except Exception:
            return []

        studies = payload.get("studies") or []
        out: list[Trial] = []
        for s in studies:
            try:
                out.append(_study_to_trial(s))
            except Exception:
                continue
        return out[:limit]


register_plugin("registry_search", "clinicaltrials_gov", ClinicalTrialsGovPlugin)
