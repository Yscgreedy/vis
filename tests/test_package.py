from vis import main
from vis.model import AnalysisReport


def test_package_exports_main() -> None:
    assert callable(main)


def test_analysis_report_defaults() -> None:
    report = AnalysisReport()
    assert report.schema_version == "0.1.0"
    assert report.modules == []
