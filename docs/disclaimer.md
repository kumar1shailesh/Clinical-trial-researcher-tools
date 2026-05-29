# Disclaimer (long form)

This software is provided to help clinical-trial researchers move faster
on routine workflow — finding trials, validating EDC data against CRF
templates and edit checks, summarising safety events, computing cohort
biostatistics, and answering regulatory questions with citations to ICH
GCP / CDISC SDTM / FDA / EMA sections.

## What the tool does NOT do

- It does not file anything with a regulator. There is no submission
  adapter in this build — by design.
- It does not certify your dataset for SDTM submission. The CRF templates
  align loosely with SDTM domains and the export is a starting point,
  not a regulatory-grade artifact.
- It does not replace investigator clinical judgment, IRB/IEC review, or
  formal monitoring.
- It does not interpret statutory text. The QA agent surfaces verbatim
  citations; the interpretation is yours.

## Data quality

- The bundled citation corpus is **illustrative** — it covers the
  most-used sections of ICH E6, CDISC SDTM IG, FDA 21 CFR, and EMA
  guidance, but it is not exhaustive. Always cross-check against the
  original publication before relying on any answer.
- The bundled synthetic EDC CSVs deliberately contain edit-check
  violations (duplicate SUBJID, AGE=150, HR=300, sub-physiological BP,
  pre-consent AE) so the test suite can prove the engine catches them.
- The bundled trial JSON is mock data — only the live
  ClinicalTrials.gov plugin reaches real registry data.

## Liability

Use of this software is at your own risk. The authors disclaim all
liability for any direct, indirect, incidental, or consequential damages
arising from its use, including but not limited to harm arising from
reliance on its output.

## Verify before you act

Three pre-flight checks before any output leaves the room:

1. **`/health` reports `allow_phi: false` and the expected plugins.**
   Anything else means the deployment is in a state you may not intend.
2. **Edit-check `error` findings are zero or each one has a manual
   override from a qualified data manager.**
3. **Every QA answer carries citations** — refuse to act on any QA
   output where `refused: true` without senior regulatory review.
