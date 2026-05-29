# Clinical Trials AI — agentic workflow assistant for trial researchers

> **Safety notice.** This is research workflow assistance. It is **not** a
> regulated EDC system, **not** validated for 21 CFR Part 11 / EU Annex 11
> submissions, and **not** a substitute for clinical judgment or regulatory
> affairs review. Use synthetic / de-identified data only unless your
> deployment environment is HIPAA / GDPR cleared.

Plug-and-play agentic platform built for the three things a clinical trial
researcher actually does day-to-day:

1. **Find past or ongoing trials** across registries (live
   ClinicalTrials.gov API by default).
2. **Capture and validate data** against CRF templates + edit checks
   (CDISC SDTM-aligned domains).
3. **Manage shared datasets** — cohort biostats, safety digests with
   auto-SAE flagging, and Safe Harbor-style de-identification.

Plus a **citation-enforced regulatory QA** agent over a bundled corpus of
ICH-GCP, CDISC SDTM, FDA, and EMA sections — the assistant refuses to
answer when it cannot cite a section.

## Architecture

```
                  ┌──────── configs/ ────────┐
                  │ default.yaml             │
                  │ crf_templates.yaml       │
                  │ edit_checks.yaml         │
                  │ adverse_events.yaml      │
                  │ citation_sources.yaml    │
                  └────────────┬─────────────┘
                               │
                       ┌───────▼────────┐
                       │  Orchestrator  │
                       └───────┬────────┘
       ┌────────────┬──────────┴───────────┬──────────────┬────────────┐
       ▼            ▼                      ▼              ▼            ▼
   TrialFinder DataManager           SafetyMonitor   Biostatistician  RegulatoryQA
       │            │                      │              │            │
   SearchEng   EDCEngine               AEEngine     AnalysisEngine    QAEngine
       │            │                      │              │            │
       └────────────┴── plugins ───────────┴──────────────┴────────────┘
        llm | registry_search | edc | citation | deidentify | notification
```

## Plugins shipped

| Category | Plugins |
| --- | --- |
| **LLM** | `mock` (deterministic — default for tests), `ollama` (default runtime, open-source local), `openai`, `anthropic` |
| **Registry search** | `clinicaltrials_gov` (default — official free API), `mock` (CI fallback) |
| **EDC** | `csv` (default — reads bundled synthetic data), `mock` (in-memory) |
| **Citation** | `local_corpus` (default — BM25-lite over ICH-GCP / CDISC / FDA / EMA), `mock` (refusal-path test) |
| **De-identify** | `safe_harbor` (default — emails, phone, MRN, DOB, IP, etc.), `mock` (passthrough — dev only) |
| **Notification** | `log` |

Add your own — see [docs/plugins.md](docs/plugins.md).

## Quickstart

```powershell
git clone https://github.com/kumar1shailesh/Clinical-trial-researcher-tools.git
cd Clinical-trial-researcher-tools
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -e .

# Inspect plugins
trials plugins

# Live trial search via ClinicalTrials.gov
trials search "type 2 diabetes" --status recruiting --limit 5

# Load the bundled synthetic EDC + run edit checks
trials edc

# AE safety digest with auto-SAE flagging
trials safety

# Cohort biostats
trials cohort
trials cohort --by-sex

# One-shot overview
trials overview

# Citation-enforced regulatory QA
trials ask "Timeline for SUSAR reporting under EMA rules"
trials ask "Which colour are Saturn's rings"          # will refuse

# API
copy .env.example .env             # set TRIALS_API_KEY
trials-serve                       # http://127.0.0.1:8500/
```

## API

All POSTs require `X-Api-Key: $TRIALS_API_KEY` unless `DISABLE_AUTH=true`
in env (local dev only).

| Endpoint | Purpose |
| --- | --- |
| `POST /trials/search` | Live trial search (ClinicalTrials.gov by default). |
| `POST /trials/search.md` | Same, Markdown. |
| `POST /edc/validate` | Load EDC data + run all edit checks. |
| `GET  /safety/digest` | AE digest + auto-SAE flagging + escalation queue. |
| `GET  /cohort/summary` / `/cohort/by_sex` | Biostatistics. |
| `GET  /overview` | One-shot status (counts + edit checks + safety + cohort). |
| `POST /qa` / `/qa.md` | Citation-enforced QA. |
| `POST /deidentify` | Safe Harbor-style redaction of free text. |
| `GET  /health`, `GET /config`, `GET /docs` | Health, config, Swagger UI. |

## Anti-hallucination QA in three layers

1. **Retrieve** — local BM25-lite over `data/citations/*.jsonl`. Refuses
   immediately if nothing comes back.
2. **Constrain** — the LLM prompt contains ONLY the cited text, with an
   explicit "refuse if not covered" instruction.
3. **Verify** — a token-overlap gate rejects answers that drift away from
   the cited material.

See [src/trials_ai/engine/qa_engine.py](src/trials_ai/engine/qa_engine.py)
and [docs/citations.md](docs/citations.md) for the full algorithm.

## Bundled data sources

| Source | Plugin | What it is |
| --- | --- | --- |
| **ClinicalTrials.gov v2 API** | `registry_search/clinicaltrials_gov` | Official, free, no key. ~400k+ studies globally. |
| **ICH E6(R2) GCP** | `citation/local_corpus` | Principles, informed consent, safety reporting, monitoring, source documents. |
| **CDISC SDTM IG (excerpts)** | `citation/local_corpus` | DM, AE, VS, IE domains + general principles. |
| **FDA 21 CFR (excerpts)** | `citation/local_corpus` | IND safety reporting (312.32), informed consent (50.25), Part 11. |
| **EMA Annex I + GCP-EU + PVR + GDPR** | `citation/local_corpus` | SUSAR timelines, EU CTR principles, GDPR research basis. |

All citation snippets are **illustrative**. Verify against the bare text
of each regulation / standard before relying on any answer.

## EDC + edit checks

CRF templates align loosely with CDISC SDTM: `DM` (demographics), `VS`
(vital signs), `AE` (adverse events). Edit checks live in
[configs/edit_checks.yaml](configs/edit_checks.yaml) — examples:

- `EC001`: AGE inside 0–120
- `EC002`: SUBJID required & unique
- `EC003`: AE start date must be on/after consent
- `EC004`: Serious AE must specify outcome
- `EC005`: SYSBP > DIABP
- `EC006`: Heart rate inside physiological range

The bundled synthetic CSVs deliberately trip each rule so the test suite
proves the engine catches them.

## Safety + de-identification

- `ALLOW_LIVE_REGISTRIES=false` forces offline mode (the orchestrator
  switches to the mock registry plugin).
- `ALLOW_PHI=false` is the default; flip it only in a HIPAA/GDPR-cleared
  environment.
- `safe_harbor` plugin redacts email, phone (IN + US), Aadhaar, PAN, SSN,
  MRN, DOB, ZIP, IP address, and URL.

## Tests

```powershell
pytest -q
```

The pytest suite forces `ALLOW_LIVE_REGISTRIES=false` and
`DISABLE_AUTH=true`, so CI never hits the live network. The suite covers
models, every plugin, all five EDC edit checks (against the seeded
findings in the synthetic CSV), AE auto-SAE + escalation, cohort biostats,
all three QA refusal paths, and every API endpoint.

## Docs

- [docs/architecture.md](docs/architecture.md) — components & data flow.
- [docs/plugins.md](docs/plugins.md) — write a plugin in 3 lines.
- [docs/data_sources.md](docs/data_sources.md) — registry APIs + caveats.
- [docs/safety.md](docs/safety.md) — PHI policy + de-identification.
- [docs/disclaimer.md](docs/disclaimer.md) — long-form notice.

## License

MIT
