from __future__ import annotations

from fastapi import Depends, FastAPI, HTTPException
from fastapi.responses import HTMLResponse, PlainTextResponse
from pydantic import BaseModel

from trials_ai import __disclaimer__, __version__
from trials_ai.agents import Orchestrator
from trials_ai.api.auth import require_api_key
from trials_ai.config import allow_live_registries, allow_phi, load_main_config, settings
from trials_ai.plugins import list_plugins
from trials_ai.reporters import to_markdown

api = FastAPI(
    title="Clinical Trials AI",
    version=__version__,
    description=__disclaimer__,
)

_ORCH = Orchestrator()


class TrialSearchRequest(BaseModel):
    query: str
    status: str | None = None
    limit: int = 10


class QARequest(BaseModel):
    question: str


class DeidentifyRequest(BaseModel):
    text: str


@api.get("/health")
def health() -> dict:
    return {
        "ok": True,
        "version": __version__,
        "allow_live_registries": allow_live_registries(),
        "allow_phi": allow_phi(),
        "plugins": {cat: list_plugins(cat) for cat in (
            "llm", "registry_search", "edc", "citation", "deidentify", "notification",
        )},
        "disclaimer": __disclaimer__,
    }


@api.get("/config")
def config(_=Depends(require_api_key)) -> dict:
    return load_main_config()


@api.post("/trials/search")
def trials_search(req: TrialSearchRequest, _=Depends(require_api_key)) -> dict:
    trials = _ORCH.trial_finder.find(req.query, status=req.status, limit=req.limit)
    return {"count": len(trials), "trials": [t.model_dump() for t in trials]}


@api.post("/trials/search.md", response_class=PlainTextResponse)
def trials_search_md(req: TrialSearchRequest, _=Depends(require_api_key)) -> str:
    return to_markdown(_ORCH.trial_finder.find(req.query, status=req.status, limit=req.limit))


@api.post("/edc/validate")
def edc_validate(_=Depends(require_api_key)) -> dict:
    return _ORCH.data_manager.validate()


@api.get("/safety/digest")
def safety_digest(_=Depends(require_api_key)) -> dict:
    return _ORCH.safety_monitor.digest().model_dump()


@api.get("/cohort/summary")
def cohort_summary(_=Depends(require_api_key)) -> dict:
    return _ORCH.biostatistician.cohort_summary().model_dump()


@api.get("/cohort/by_sex")
def cohort_by_sex(_=Depends(require_api_key)) -> dict:
    return {"groups": [c.model_dump() for c in _ORCH.biostatistician.split_by_sex()]}


@api.get("/overview")
def overview(_=Depends(require_api_key)) -> dict:
    return _ORCH.overview()


@api.post("/qa")
def qa(req: QARequest, _=Depends(require_api_key)) -> dict:
    return _ORCH.regulatory_qa.ask(req.question).model_dump()


@api.post("/qa.md", response_class=PlainTextResponse)
def qa_md(req: QARequest, _=Depends(require_api_key)) -> str:
    return to_markdown(_ORCH.regulatory_qa.ask(req.question))


@api.post("/deidentify")
def deidentify(req: DeidentifyRequest, _=Depends(require_api_key)) -> dict:
    from trials_ai.plugins import get_plugin
    from trials_ai.config import selected_plugin

    plugin = get_plugin("deidentify", selected_plugin("deidentify") or "safe_harbor")
    return {"text": plugin.redact_text(req.text)}


@api.get("/", response_class=HTMLResponse)
def dashboard() -> str:
    return _DASHBOARD


_DASHBOARD = f"""\
<!doctype html><html><head><title>Clinical Trials AI</title>
<style>
 body {{ font-family: system-ui, sans-serif; max-width: 760px; margin: 40px auto; color: #222; }}
 code {{ background: #f4f4f4; padding: 2px 6px; border-radius: 4px; }}
 ul {{ line-height: 1.7; }} h1 {{ margin-bottom: 0; }} small {{ color: #888; }}
 .warn {{ background: #fff3cd; padding: 10px; border-radius: 6px; }}
</style></head>
<body>
<h1>Clinical Trials AI</h1>
<small>API up. Swagger at <a href="/docs">/docs</a>.</small>
<p class="warn"><strong>Safety notice.</strong> {__disclaimer__}</p>
<h2>Endpoints</h2>
<ul>
 <li><code>POST /trials/search</code> — query ClinicalTrials.gov (live by default)</li>
 <li><code>POST /edc/validate</code> — load EDC data and run edit checks</li>
 <li><code>GET  /safety/digest</code> — AE digest + auto-SAE flagging</li>
 <li><code>GET  /cohort/summary</code> / <code>/cohort/by_sex</code> — biostatistics</li>
 <li><code>GET  /overview</code> — one-shot status</li>
 <li><code>POST /qa</code> / <code>/qa.md</code> — citation-enforced regulatory QA</li>
 <li><code>POST /deidentify</code> — Safe Harbor-style redaction of free text</li>
</ul>
</body></html>
"""


def main() -> None:
    import uvicorn

    uvicorn.run("trials_ai.api.server:api", host=settings.host, port=settings.port)


if __name__ == "__main__":
    main()
