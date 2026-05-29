"""Citation-enforced QA over ICH-GCP / CDISC / FDA / EMA."""
from __future__ import annotations

from trials_ai.agents import Orchestrator
from trials_ai.reporters import to_markdown


def main() -> None:
    qa = Orchestrator().regulatory_qa
    for q in [
        "What is the timeline for reporting a SUSAR under EMA rules?",
        "What variables belong to the SDTM Demographics domain?",
        "Which colour are Saturn's rings?",     # off-corpus — must refuse
    ]:
        print(to_markdown(qa.ask(q)))
        print("\n---\n")


if __name__ == "__main__":
    main()
