from pathlib import Path

from vis.graph import GraphBuilder
from vis.resolver import AnalysisEngine

SAMPLE_PATH = Path(__file__).resolve().parents[1] / "samples" / "mini_service"


def test_analysis_engine_builds_report_for_sample() -> None:
    report = AnalysisEngine(SAMPLE_PATH).build_report()

    assert {module.name for module in report.modules} == {"", "app", "services"}
    assert len(report.entry_points) == 1
    assert any(callable_node.qualified_name == "app.main" for callable_node in report.callables)
    assert any(class_node.qualified_name == "services.Greeter" for class_node in report.classes)
    assert any(edge.kind.value == "invoke" for edge in report.interaction_edges)
    assert any(edge.kind.value == "instantiate" for edge in report.interaction_edges)


def test_component_graph_detects_cross_module_dependency() -> None:
    report = AnalysisEngine(SAMPLE_PATH).build_report()
    component_edges = GraphBuilder().component_edges(report)

    assert len(component_edges) == 1
    assert component_edges[0].kind.value == "depend_on"
