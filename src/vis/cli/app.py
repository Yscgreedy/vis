from __future__ import annotations

import json
from pathlib import Path

import typer

from vis.export import to_json
from vis.graph import GraphBuilder
from vis.model import AnalysisReport
from vis.resolver import AnalysisEngine

app = typer.Typer(
    help="Static interaction analysis for Python codebases.",
    no_args_is_help=True,
)


def _build_report(path: Path) -> tuple[Path, AnalysisReport]:
    target = path.resolve()
    engine = AnalysisEngine(target)
    return target, engine.build_report()


@app.command()
def scan(
    path: Path = typer.Argument(Path("."), exists=True, file_okay=False, resolve_path=True),
    json_output: bool = typer.Option(False, "--json", help="Emit JSON instead of a text summary."),
) -> None:
    target, report = _build_report(path)
    summary = GraphBuilder().summarize(report)
    if json_output:
        typer.echo(to_json(report))
        return

    typer.echo(f"Repository: {target}")
    typer.echo(f"Modules: {summary.module_count}")
    typer.echo(f"Callables: {summary.callable_count}")
    typer.echo(f"Classes: {summary.class_count}")
    typer.echo(f"Components: {summary.component_count}")
    typer.echo(f"Entry points: {summary.entry_point_count}")
    typer.echo(f"Interaction edges: {summary.interaction_edge_count}")


@app.command()
def entries(
    path: Path = typer.Argument(Path("."), exists=True, file_okay=False, resolve_path=True),
    json_output: bool = typer.Option(False, "--json", help="Emit JSON instead of a text list."),
) -> None:
    _, report = _build_report(path)
    if json_output:
        payload = [entry.model_dump(mode="json") for entry in report.entry_points]
        typer.echo(json.dumps(payload, indent=2))
        return

    if not report.entry_points:
        typer.echo("No entry points detected.")
        return

    for entry in report.entry_points:
        typer.echo(f"{entry.kind}: {entry.label} -> {entry.target_callable_id}")


@app.command()
def graph(
    path: Path = typer.Argument(Path("."), exists=True, file_okay=False, resolve_path=True),
    json_output: bool = typer.Option(False, "--json", help="Emit JSON instead of a text list."),
) -> None:
    _, report = _build_report(path)
    edges = GraphBuilder().component_edges(report)
    if json_output:
        payload = [edge.model_dump(mode="json") for edge in edges]
        typer.echo(json.dumps(payload, indent=2))
        return

    if not edges:
        typer.echo("No component interaction edges detected.")
        return

    for edge in edges:
        typer.echo(f"{edge.kind}: {edge.source} -> {edge.target} ({edge.mechanism})")


@app.command()
def component(
    identifier: str = typer.Argument(..., help="Component id or name."),
    path: Path = typer.Option(Path("."), "--path", exists=True, file_okay=False, resolve_path=True),
    json_output: bool = typer.Option(False, "--json", help="Emit JSON instead of a text summary."),
) -> None:
    _, report = _build_report(path)
    graph_builder = GraphBuilder()
    component_node = graph_builder.find_component(report, identifier)
    if component_node is None:
        typer.echo(f"Component not found: {identifier}")
        raise typer.Exit(code=1)

    if json_output:
        typer.echo(json.dumps(component_node.model_dump(mode="json"), indent=2))
        return

    typer.echo(f"Component: {component_node.name}")
    typer.echo(f"Id: {component_node.id}")
    typer.echo(f"Modules: {', '.join(component_node.module_ids) or '-'}")
    typer.echo(f"Classes: {len(component_node.class_ids)}")
    typer.echo(f"Callables: {len(component_node.callable_ids)}")


@app.command()
def export(
    path: Path = typer.Argument(Path("."), exists=True, file_okay=False, resolve_path=True),
) -> None:
    _, report = _build_report(path)
    typer.echo(to_json(report))
