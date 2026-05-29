from __future__ import annotations

from trials_ai.engine import QAEngine
from trials_ai.plugins import get_plugin


def test_qa_returns_citations_for_ich_gcp_topic():
    qa = QAEngine(
        citation_plugin=get_plugin("citation", "local_corpus"),
        llm_plugin=get_plugin("llm", "mock"),
    )
    resp = qa.ask("How is informed consent obtained under ICH GCP?")
    assert not resp.refused
    assert resp.citations
    assert any(c.source_id == "ich_gcp" for c in resp.citations)


def test_qa_refuses_when_no_citations():
    qa = QAEngine(
        citation_plugin=get_plugin("citation", "mock"),
        llm_plugin=get_plugin("llm", "mock"),
    )
    resp = qa.ask("What is the half-life of caffeine?")
    assert resp.refused
    assert resp.reason == "no_citations"


def test_qa_picks_up_cdisc_for_sdtm_query():
    qa = QAEngine(
        citation_plugin=get_plugin("citation", "local_corpus"),
        llm_plugin=get_plugin("llm", "mock"),
    )
    resp = qa.ask("Which variables belong to the SDTM demographics domain?")
    assert any(c.source_id == "cdisc_sdtm" for c in resp.citations)
