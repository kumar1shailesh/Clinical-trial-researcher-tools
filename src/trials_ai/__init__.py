"""Agentic AI for clinical trial researchers — trial discovery, EDC,
safety monitoring, biostatistics summaries, and citation-enforced QA."""

from trials_ai.models import AdverseEvent, Citation, Subject, Trial, Visit

__all__ = ["AdverseEvent", "Citation", "Subject", "Trial", "Visit"]
__version__ = "0.1.0"
__disclaimer__ = (
    "For research-workflow assistance only. Not a regulated EDC system, not "
    "for primary clinical decisions, and not validated for 21 CFR Part 11 / "
    "EU Annex 11 submission. Process synthetic / de-identified data only "
    "unless your environment is HIPAA/GDPR-cleared."
)
