from __future__ import annotations

from pydantic import BaseModel, Field

from vis.model.edges import InteractionEdge
from vis.model.nodes import Callable, Class, Component, EntryPoint, Module, ResourceBoundary, Symbol, WiringPoint


class AnalysisReport(BaseModel):
    schema_version: str = "0.1.0"
    repository: str | None = None
    modules: list[Module] = Field(default_factory=list)
    symbols: list[Symbol] = Field(default_factory=list)
    callables: list[Callable] = Field(default_factory=list)
    classes: list[Class] = Field(default_factory=list)
    components: list[Component] = Field(default_factory=list)
    entry_points: list[EntryPoint] = Field(default_factory=list)
    resource_boundaries: list[ResourceBoundary] = Field(default_factory=list)
    wiring_points: list[WiringPoint] = Field(default_factory=list)
    interaction_edges: list[InteractionEdge] = Field(default_factory=list)
