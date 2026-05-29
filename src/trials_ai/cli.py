from __future__ import annotations

from pathlib import Path

import typer
from rich.console import Console
from rich.table import Table

from trials_ai import __disclaimer__
from trials_ai.agents import Orchestrator
from trials_ai.reporters import to_json, to_markdown

app = typer.Typer(add_completion=False, help="Clinical trial researcher assistant (workflow only — verify everything)")
console = Console()


@app.command()
def search(
    query: str = typer.Argument(..., help="Free-text query, e.g. 'breast cancer immunotherapy'"),
    status: str | None = typer.Option(None, "--status", help="recruiting | completed | active_not_recruiting | …"),
    limit: int = typer.Option(10, "--limit", "-n"),
    output: str = typer.Option("table", "--output", "-o"),
    out_file: Path = typer.Option(None, "--out-file"),
) -> None:
    """Search ClinicalTrials.gov (or the configured registry plugin)."""
    trials = Orchestrator().trial_finder.find(query, status=status, limit=limit)
    if output == "json":
        rendered = to_json(trials)
    elif output == "markdown":
        rendered = to_markdown(trials)
    else:
        t = Table(title=f"Trials matching '{query}' ({len(trials)})")
        t.add_column("ID"); t.add_column("Phase"); t.add_column("Status"); t.add_column("Title", overflow="fold")
        for tr in trials:
            t.add_row(tr.trial_id, (tr.phase.value if tr.phase else "—"), tr.status.value, tr.title[:80])
        console.print(t)
        rendered = None

    if rendered is not None:
        if out_file:
            out_file.write_text(rendered, encoding="utf-8")
            console.print(f"[green]wrote[/green] {out_file}")
        else:
            print(rendered)


@app.command("edc")
def edc_validate(
    output: str = typer.Option("table", "--output", "-o"),
) -> None:
    """Load EDC data and run all edit checks."""
    out = Orchestrator().data_manager.validate()
    counts = out["counts"]; findings = out["findings"]
    console.print(f"[bold]Counts:[/bold] subjects={counts['subjects']}, visits={counts['visits']}, aes={counts['aes']}")
    if output == "json":
        print(to_json(findings))
        return
    t = Table(title=f"Edit-check findings ({len(findings)})")
    t.add_column("Sev"); t.add_column("Check"); t.add_column("Form"); t.add_column("Subject"); t.add_column("Message", overflow="fold")
    for f in findings:
        t.add_row(f["severity"], f["check_id"], f["form"], f.get("subject_id") or "—", f["message"])
    console.print(t)


@app.command("safety")
def safety_digest(
    output: str = typer.Option("markdown", "--output", "-o"),
) -> None:
    """Safety digest — AE breakdown + auto-escalation."""
    d = Orchestrator().safety_monitor.digest()
    print(to_json(d) if output == "json" else to_markdown(d))


@app.command()
def cohort(
    by_sex: bool = typer.Option(False, "--by-sex", help="Split summary by sex"),
) -> None:
    """Cohort biostatistics."""
    bio = Orchestrator().biostatistician
    if by_sex:
        print(to_json(bio.split_by_sex()))
    else:
        print(to_markdown(bio.cohort_summary()))


@app.command()
def ask(question: str = typer.Argument(..., help="Plain-English regulatory / methodology question")) -> None:
    """Citation-enforced QA over ICH-GCP / CDISC SDTM / FDA / EMA corpus."""
    print(to_markdown(Orchestrator().regulatory_qa.ask(question)))


@app.command()
def overview() -> None:
    """One-shot status: edit checks + safety + cohort summary."""
    print(to_json(Orchestrator().overview()))


@app.command("plugins")
def list_plugins_cmd() -> None:
    from trials_ai.plugins import list_plugins
    for cat in ("llm", "registry_search", "edc", "citation", "deidentify", "notification"):
        console.print(f"[bold]{cat}[/bold]: " + ", ".join(list_plugins(cat)))


@app.callback()
def _disclaimer() -> None:
    """trials — clinical research workflow assistant."""
    console.print(f"[dim]{__disclaimer__}[/dim]")


if __name__ == "__main__":
    app()
