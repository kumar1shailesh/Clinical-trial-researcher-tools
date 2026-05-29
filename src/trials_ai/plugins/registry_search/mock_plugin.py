from __future__ import annotations

import json
from pathlib import Path

from trials_ai.models import Trial
from trials_ai.plugins.base import RegistrySearchPlugin
from trials_ai.plugins.registry import register_plugin


class MockRegistryPlugin(RegistrySearchPlugin):
    """Reads pre-canned trials from data/sample_trials.json. Offline-friendly
    and used by the test suite."""

    name = "mock"
    DEFAULT_PATH = Path("./data/sample_trials.json")

    def __init__(self, path: str | Path | None = None) -> None:
        self.path = Path(path or self.DEFAULT_PATH)

    def search(self, query: str, *, status: str | None = None,
               limit: int = 10) -> list[Trial]:
        if not self.path.exists():
            return []
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            return []
        q = query.lower()
        out: list[Trial] = []
        for row in data:
            blob = " ".join([
                str(row.get("title", "")),
                " ".join(row.get("conditions") or []),
                " ".join(row.get("interventions") or []),
                str(row.get("summary", "")),
            ]).lower()
            if q and q not in blob:
                continue
            try:
                out.append(Trial(**row))
            except Exception:
                continue
            if len(out) >= limit:
                break
        return out


register_plugin("registry_search", "mock", MockRegistryPlugin)
