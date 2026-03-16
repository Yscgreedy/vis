from __future__ import annotations

from pydantic import BaseModel, Field

from vis.model.enums import ConfidenceLevel, EvidenceKind


class Evidence(BaseModel):
    kind: EvidenceKind = EvidenceKind.INFERENCE
    path: str | None = None
    line: int | None = Field(default=None, ge=1)
    column: int | None = Field(default=None, ge=1)
    snippet: str | None = None
    detail: str | None = None
    confidence: ConfidenceLevel = ConfidenceLevel.MEDIUM
