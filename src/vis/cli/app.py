from __future__ import annotations

import json

import typer

from vis.model import AnalysisReport

app = typer.Typer(
    help="Static interaction analysis for Python codebases.",
    no_args_is_help=True,
)


def _placeholder(command_name: str) -> None:
    typer.echo(f"{command_name} is not implemented yet.")


@app.command()
def scan() -> None:
    _placeholder("scan")


@app.command()
def entries() -> None:
    _placeholder("entries")


@app.command()
def graph() -> None:
    _placeholder("graph")


@app.command()
def component(component_id: str | None = None) -> None:
    if component_id:
        typer.echo(f"component {component_id!r} is not implemented yet.")
        return
    _placeholder("component")


@app.command()
def export() -> None:
    """Emit the current minimal report shape as formatted JSON."""
    report = AnalysisReport()
    typer.echo(json.dumps(report.model_dump(mode="json"), indent=2))
