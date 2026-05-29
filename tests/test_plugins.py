from __future__ import annotations

from trials_ai.plugins import get_plugin, list_plugins


def test_all_plugin_categories_discovered():
    assert {"mock", "ollama", "openai", "anthropic"} <= set(list_plugins("llm"))
    assert {"mock", "clinicaltrials_gov"} <= set(list_plugins("registry_search"))
    assert {"mock", "csv"} <= set(list_plugins("edc"))
    assert {"local_corpus", "mock"} <= set(list_plugins("citation"))
    assert {"mock", "safe_harbor"} <= set(list_plugins("deidentify"))
    assert {"log"} <= set(list_plugins("notification"))


def test_mock_edc_returns_data():
    plugin = get_plugin("edc", "mock")
    assert plugin.subjects()
    assert plugin.visits()
    assert plugin.adverse_events()


def test_csv_edc_loads_synthetic():
    plugin = get_plugin("edc", "csv")
    assert len(plugin.subjects()) >= 5
    assert len(plugin.visits()) >= 5
    assert len(plugin.adverse_events()) >= 5


def test_safe_harbor_redacts_obvious_pii():
    plugin = get_plugin("deidentify", "safe_harbor")
    out = plugin.redact_text("Contact john.doe@example.com or +91 9812345678; MRN-123456; DOB 12/05/1985")
    assert "REDACTED:EMAIL" in out
    assert "REDACTED:PHONE_IN" in out
    assert "REDACTED:MRN" in out
    assert "REDACTED:DOB" in out


def test_local_corpus_returns_citations():
    plugin = get_plugin("citation", "local_corpus")
    cits = plugin.search("inform consent declaration helsinki", top_k=3)
    assert any(c.source_id == "ich_gcp" for c in cits)


def test_mock_registry_returns_matches():
    plugin = get_plugin("registry_search", "mock")
    out = plugin.search("diabetes")
    assert any("diabetes" in t.title.lower() or "diabetes" in " ".join(t.conditions).lower() for t in out)


def test_live_registry_blocked_when_disabled():
    """ALLOW_LIVE_REGISTRIES=false (set in conftest) must keep the
    clinicaltrials.gov plugin from going to the network."""
    plugin = get_plugin("registry_search", "clinicaltrials_gov")
    assert plugin.search("anything") == []
