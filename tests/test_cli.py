from pathlib import Path

from typer.testing import CliRunner

from vis.cli import app

SAMPLE_PATH = Path(__file__).resolve().parents[1] / "samples" / "mini_service"


def test_help_renders() -> None:
    result = CliRunner().invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "Static interaction analysis" in result.stdout


def test_export_outputs_report_json() -> None:
    result = CliRunner().invoke(app, ["export", str(SAMPLE_PATH)])
    assert result.exit_code == 0
    assert '"schema_version": "0.1.0"' in result.stdout
    assert '"repository": "mini_service"' in result.stdout


def test_scan_outputs_summary_for_sample() -> None:
    result = CliRunner().invoke(app, ["scan", str(SAMPLE_PATH)])
    assert result.exit_code == 0
    assert "Modules: 3" in result.stdout
    assert "Entry points: 1" in result.stdout


def test_entries_json_lists_script_entry() -> None:
    result = CliRunner().invoke(app, ["entries", str(SAMPLE_PATH), "--json"])
    assert result.exit_code == 0
    assert '"kind": "script"' in result.stdout
    assert '"label": "app:main"' in result.stdout


def test_component_command_returns_component_summary() -> None:
    result = CliRunner().invoke(app, ["component", "app", "--path", str(SAMPLE_PATH)])
    assert result.exit_code == 0
    assert "Component: app" in result.stdout
    assert "Callables: 1" in result.stdout
