from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml
from pydantic_settings import BaseSettings, SettingsConfigDict

REPO_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    trials_api_key: str | None = None
    trials_config_path: str = str(REPO_ROOT / "configs" / "default.yaml")

    host: str = "127.0.0.1"
    port: int = 8500
    disable_auth: bool = False

    ollama_base_url: str = "http://localhost:11434"
    openai_api_key: str | None = None
    anthropic_api_key: str | None = None

    allow_phi: bool = False
    allow_live_registries: bool = True


settings = Settings()


@lru_cache(maxsize=1)
def load_main_config() -> dict[str, Any]:
    path = Path(settings.trials_config_path)
    if not path.exists():
        return {}
    with path.open("r", encoding="utf-8") as fh:
        data = yaml.safe_load(fh) or {}
    return data if isinstance(data, dict) else {}


def _load(name: str) -> dict[str, Any]:
    path = REPO_ROOT / "configs" / name
    if not path.exists():
        return {}
    with path.open("r", encoding="utf-8") as fh:
        data = yaml.safe_load(fh) or {}
    return data if isinstance(data, dict) else {}


@lru_cache(maxsize=1)
def load_crf_templates() -> dict[str, Any]:
    return _load("crf_templates.yaml")


@lru_cache(maxsize=1)
def load_edit_checks() -> list[dict[str, Any]]:
    return _load("edit_checks.yaml").get("checks") or []


@lru_cache(maxsize=1)
def load_adverse_event_policy() -> dict[str, Any]:
    return _load("adverse_events.yaml")


@lru_cache(maxsize=1)
def load_citation_sources() -> dict[str, Any]:
    return _load("citation_sources.yaml")


def selected_plugin(category: str) -> str:
    return ((load_main_config().get("plugins") or {}).get(category)) or ""


def llm_settings(provider: str) -> dict[str, Any]:
    return (load_main_config().get("llm") or {}).get(provider) or {}


def edc_settings() -> dict[str, Any]:
    return load_main_config().get("edc") or {}


def qa_config() -> dict[str, Any]:
    return load_main_config().get("qa") or {}


def safety_flags() -> dict[str, Any]:
    return load_main_config().get("safety") or {}


def allow_live_registries() -> bool:
    if not settings.allow_live_registries:
        return False
    return bool(safety_flags().get("allow_live_registries", True))


def allow_phi() -> bool:
    return bool(settings.allow_phi)
