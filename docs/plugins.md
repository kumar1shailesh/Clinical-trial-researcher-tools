# Writing a plugin

Every external surface is a registered plugin. Contracts live in
[src/trials_ai/plugins/base.py](../src/trials_ai/plugins/base.py).
Plugin modules under `src/trials_ai/plugins/<category>/` are
auto-discovered.

## Three-line pattern

```python
from trials_ai.plugins import RegistrySearchPlugin, register_plugin
from trials_ai.models import Trial


class WHOICTRPPlugin(RegistrySearchPlugin):
    name = "who_ictrp"

    def search(self, query, *, status=None, limit=10) -> list[Trial]:
        ...   # call the WHO ICTRP search endpoint


register_plugin("registry_search", "who_ictrp", WHOICTRPPlugin)
```

Then set `plugins.registry_search: who_ictrp` in `configs/default.yaml`.

## Contracts

| Category | Interface |
| --- | --- |
| `LLMPlugin` | `generate(prompt, system=None) -> str` |
| `RegistrySearchPlugin` | `search(query, *, status=None, limit=10) -> list[Trial]` |
| `EDCPlugin` | `subjects() / visits() / adverse_events() -> list[...]` |
| `CitationPlugin` | `search(question, top_k=5) -> list[Citation]` |
| `DeidentifyPlugin` | `redact_text(text) -> str` |
| `NotificationPlugin` | `send(*, subject, body, **meta) -> bool` |

## Recommended next plugins

- **`registry_search/who_ictrp`** — WHO International Clinical Trials
  Registry Platform meta-search.
- **`registry_search/ctri`** — Clinical Trials Registry — India (would
  require scraping or a future official API).
- **`registry_search/eu_ctr`** — EU Clinical Trials Information System.
- **`edc/rest`** — talk to your live EDC vendor's REST API.
- **`edc/odm_xml`** — read/write CDISC ODM-XML for full data round-trip.
- **`citation/embeddings`** — sentence-transformers / Vertex embeddings;
  keep `local_corpus` as the offline fallback.
- **`deidentify/presidio`** — Microsoft Presidio for richer entity
  recognition.

## Discovery

`get_plugin("registry_search", "clinicaltrials_gov")` triggers a lazy
walk of `trials_ai/plugins/registry_search/` and imports each module,
which runs your `register_plugin(...)`. `list_plugins(category)`
enumerates what's currently registered.
