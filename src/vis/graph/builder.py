from __future__ import annotations

from dataclasses import dataclass

from vis.model import AnalysisReport, Component, InteractionEdge


@dataclass(slots=True)
class GraphSummary:
    module_count: int
    callable_count: int
    class_count: int
    component_count: int
    entry_point_count: int
    interaction_edge_count: int


class GraphBuilder:
    def summarize(self, report: AnalysisReport) -> GraphSummary:
        return GraphSummary(
            module_count=len(report.modules),
            callable_count=len(report.callables),
            class_count=len(report.classes),
            component_count=len(report.components),
            entry_point_count=len(report.entry_points),
            interaction_edge_count=len(report.interaction_edges),
        )

    def component_edges(self, report: AnalysisReport) -> list[InteractionEdge]:
        component_ids = {component.id for component in report.components}
        return [
            edge
            for edge in report.interaction_edges
            if edge.source in component_ids and edge.target in component_ids
        ]

    def find_component(self, report: AnalysisReport, identifier: str) -> Component | None:
        for component in report.components:
            if component.id == identifier or component.name == identifier:
                return component
        return None
