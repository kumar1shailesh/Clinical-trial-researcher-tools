# Data sources — registries and corpus

## ClinicalTrials.gov (live)

- **API URL**: `https://clinicaltrials.gov/api/v2/studies`
- **Auth**: none
- **Coverage**: ~400k+ studies globally; the primary US trial registry.
- **Quality**: as good as the sponsor's submission; "phase" and "status"
  are particularly clean. Site-level info is sometimes sparse.
- **Plugin**: [src/trials_ai/plugins/registry_search/clinicaltrials_gov_plugin.py](../src/trials_ai/plugins/registry_search/clinicaltrials_gov_plugin.py)
- **Gating**: blocked when `ALLOW_LIVE_REGISTRIES=false` is set in env or
  YAML — the engine returns an empty list rather than hitting the network.

## Other registries to wire

| Registry | URL | Notes |
| --- | --- | --- |
| WHO ICTRP | https://trialsearch.who.int/ | Federated meta-registry. |
| EU CTIS | https://euclinicaltrials.eu/ | EU Clinical Trials Information System (CTIS). |
| CTRI India | https://ctri.nic.in/ | No public API at the moment; scraping the search results is the usual path. |
| Japan jRCT | https://jrct.niph.go.jp/ | Japan registry. |
| ANZCTR | https://www.anzctr.org.au/ | Australia + New Zealand. |

Each of those is a 50-line plugin — see
[docs/plugins.md](plugins.md).

## Citation corpus (offline)

JSONL files under [data/citations/](../data/citations/):

| File | Coverage |
| --- | --- |
| `ich_gcp_sections.jsonl` | ICH E6(R2) Sections 2, 4.8, 4.11, 5.1, 5.18, 6.10, 8 |
| `cdisc_sdtm_sections.jsonl` | DM, AE, VS, IE domains + general SDTM principles |
| `fda_guidance_sections.jsonl` | 21 CFR 312.32, 50.25, Part 11, risk-based monitoring |
| `ema_guidance_sections.jsonl` | EU CTR Annex I, GCP-EU, SUSAR timelines, GDPR for research |

Add a JSONL line per section you care about. The plugin auto-loads on
next start.
