# Architecture

```
              ┌─────── configs/ ───────┐
              │ default.yaml           │
              │ crf_templates.yaml     │
              │ edit_checks.yaml       │
              │ adverse_events.yaml    │
              │ citation_sources.yaml  │
              └──────────┬─────────────┘
                         │
                  ┌──────▼──────┐
                  │ Orchestrator │
                  └──────┬──────┘
   ┌─────────┬───────────┴──────────┬───────────────┬──────────────┐
   ▼         ▼                      ▼               ▼              ▼
TrialFinder DataManager       SafetyMonitor   Biostatistician  RegulatoryQA
   │         │                       │              │              │
SearchEng EDCEngine               AEEngine    AnalysisEngine     QAEngine
                                                                     │
                                                          Citation plugin
                                                            + LLM plugin
```

## Pipeline 1 — Trial search

`TrialFinder.find(query, status, limit)` delegates to the configured
registry plugin (`clinicaltrials_gov` by default). The orchestrator
auto-switches to the `mock` plugin when `ALLOW_LIVE_REGISTRIES=false` —
the same code path runs offline in CI.

The `clinicaltrials_gov` plugin maps the v2 JSON schema into our `Trial`
model — phase / status enum normalisation, country dedup, sponsor name
extraction, brief-summary truncation. Network failure is non-fatal: an
empty list comes back and the caller decides.

## Pipeline 2 — EDC validation

`DataManager.validate()`:

1. Pulls subjects / visits / AEs from the configured EDC plugin.
2. Runs `EDCEngine.check_all(...)`:
   - **Subject checks** — unique SUBJID (`EC002`), AGE range (`EC001`).
   - **Visit checks** — HR range (`EC006`), SYSBP > DIABP (`EC005`).
   - **AE checks** — start date ≥ consent (`EC003`, warn),
     SAE-requires-outcome (`EC004`, error).
3. Returns counts + a list of `EditCheckFinding`s.

CRF templates + edit checks both live in YAML — change validation policy
without code.

## Pipeline 3 — AE safety

`SafetyMonitor.digest()`:

1. `autoflag_sae` promotes obviously-serious verbatim terms (anaphylaxis,
   cardiac arrest, MI, stroke, …) to `serious=True`.
2. `digest` aggregates counts by severity + causality and produces the
   escalation queue:
   - Any SAE (when `escalate_when.any_sae: true`).
   - Any AE at or above the configured causality threshold (default
     `probable`).

## Pipeline 4 — Cohort biostats

`AnalysisEngine.summarise` returns `n`, withdrawn count, age mean ± SD,
sex distribution, country distribution. `compare_cohorts(subjects, attr)`
splits by any attribute (sex, country, …) and returns one
`CohortSummary` per group.

## Pipeline 5 — Citation-enforced QA

```
question
   │
   ▼
[citation plugin].search(question, top_k=5)
   │
   ▼
empty? ─── refuse "no_citations"
   │
   ▼
prompt with cited text only
   │
   ▼
[llm plugin].generate(...)
   │
   ▼
contains REFUSAL_MARKER ─── refuse "llm_refused"
   │
   ▼
token-overlap gate < min_overlap ─── refuse "low_overlap"
   │
   ▼
answer + citations
```

Every accepted response includes `Citation` objects with `source_id`,
`section_id`, and the snippet that grounded the answer.

## Audit + safety

- Every agent decision writes an append-only JSON line to
  `audit_log.jsonl`.
- `ALLOW_LIVE_REGISTRIES=false` (env or YAML) forces every registry call
  to the mock plugin.
- `ALLOW_PHI=false` is the default and surfaces in `/health`; the
  `safe_harbor` plugin redacts common identifier patterns before any text
  is passed to an LLM.
