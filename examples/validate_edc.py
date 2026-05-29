"""Load the bundled synthetic EDC data and run edit checks."""
from __future__ import annotations

from trials_ai.agents import Orchestrator
from trials_ai.reporters import to_json


def main() -> None:
    out = Orchestrator().data_manager.validate()
    print(to_json(out))


if __name__ == "__main__":
    main()
