from __future__ import annotations

from pydantic import BaseModel, Field

from vis.model.enums import BoundaryType, ConfidenceLevel, EdgeKind, Mechanism, SyncMode
from vis.model.evidence import Evidence
from vis.model.ids import stable_id


class InteractionEdge(BaseModel):
    id: str
    source: str
    target: str
    kind: EdgeKind
    mechanism: Mechanism
    sync_mode: SyncMode = SyncMode.UNKNOWN
    boundary_type: BoundaryType = BoundaryType.IN_PROCESS
    confidence: ConfidenceLevel = ConfidenceLevel.MEDIUM
    status: str = "inferred"
    evidence: list[Evidence] = Field(default_factory=list)

    @classmethod
    def create(
        cls,
        source: str,
        target: str,
        *,
        kind: EdgeKind,
        mechanism: Mechanism,
        sync_mode: SyncMode = SyncMode.UNKNOWN,
        boundary_type: BoundaryType = BoundaryType.IN_PROCESS,
        confidence: ConfidenceLevel = ConfidenceLevel.MEDIUM,
        status: str = "inferred",
        evidence: list[Evidence] | None = None,
    ) -> "InteractionEdge":
        return cls(
            id=stable_id("edge", source, target, kind.value, mechanism.value),
            source=source,
            target=target,
            kind=kind,
            mechanism=mechanism,
            sync_mode=sync_mode,
            boundary_type=boundary_type,
            confidence=confidence,
            status=status,
            evidence=evidence or [],
        )
