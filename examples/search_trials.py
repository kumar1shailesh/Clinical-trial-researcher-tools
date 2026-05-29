"""Search ClinicalTrials.gov via the live plugin and print results."""
from __future__ import annotations

from trials_ai.agents import Orchestrator
from trials_ai.reporters import to_markdown


def main() -> None:
    trials = Orchestrator().trial_finder.find("type 2 diabetes", status="recruiting", limit=5)
    print(to_markdown(trials))


if __name__ == "__main__":
    main()
