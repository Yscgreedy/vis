from typer.testing import CliRunner

from vis.cli import app


def test_help_renders() -> None:
    result = CliRunner().invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "Static interaction analysis" in result.stdout


def test_export_outputs_report_json() -> None:
    result = CliRunner().invoke(app, ["export"])
    assert result.exit_code == 0
    assert '"schema_version": "0.1.0"' in result.stdout
