# Safety model

This platform handles data that may include protected health information
(PHI) under HIPAA in the US and personal data under GDPR in the EU. The
default posture is **block first, ask later**.

## Layer 1 — Env gates

| Variable | Default | Effect when on |
| --- | --- | --- |
| `ALLOW_PHI=true` | **false** | Lets you point the EDC plugin at real subject CSVs. Without this, the platform assumes the data is synthetic / de-identified. |
| `ALLOW_LIVE_REGISTRIES=true` | **true** | Permits live network calls to ClinicalTrials.gov etc. Set false in air-gapped CI. |
| `SUBMIT_TO_GSTN=true` | (n/a here) | Reserved — submission-style adapters do not ship. |

The orchestrator's `_init_` checks `ALLOW_LIVE_REGISTRIES` and substitutes
the `mock` registry plugin when off, so test runs never reach the wire.

## Layer 2 — Citation-enforced QA

Three refusal paths protect the user: `no_citations`, `llm_refused`,
`low_overlap`. See [architecture.md](architecture.md) for the algorithm
and [../src/trials_ai/engine/qa_engine.py](../src/trials_ai/engine/qa_engine.py)
for the code.

## Layer 3 — De-identification

The `safe_harbor` plugin redacts common identifiers:

- Email
- Phone (India + US)
- Aadhaar / PAN / SSN
- MRN
- DOB
- ZIP (US) / IP address
- URL

This is **not** a substitute for formal HIPAA Safe Harbor
de-identification under 45 CFR §164.514(b)(2). Treat the plugin as a
sanity check on free-text fields before they leave the box.

## Layer 4 — Audit log

Every agent decision writes a JSON line to `audit_log.jsonl`:

```json
{"ts": "2026-05-29T15:00:00+00:00", "agent": "data_manager",
 "event": "edit_checks_run",
 "subjects": 9, "visits": 8, "aes": 7, "findings": 6, "errors": 4}
```

Mount the file on a write-only volume in production so an operator cannot
post-edit it.

## Things this tool deliberately does NOT do

- Submit anything to a regulator (FDA / CDSCO / EMA / GSTN).
- Replace an investigator's clinical judgment.
- Replace your IRB / IEC / ethics committee review.
- Process real patient identifiers without `ALLOW_PHI=true` and a cleared
  deployment environment.
