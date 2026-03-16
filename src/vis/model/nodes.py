from __future__ import annotations

from pydantic import BaseModel, Field, model_validator

from vis.model.enums import BoundaryType, ConfidenceLevel, EntryKind
from vis.model.ids import stable_id


class Module(BaseModel):
    id: str
    name: str
    path: str

    @classmethod
    def create(cls, name: str, path: str) -> "Module":
        return cls(id=stable_id("module", name, path), name=name, path=path)


class Symbol(BaseModel):
    id: str
    name: str
    module_id: str
    qualified_name: str

    @classmethod
    def create(cls, name: str, module_id: str, qualified_name: str) -> "Symbol":
        return cls(
            id=stable_id("symbol", qualified_name),
            name=name,
            module_id=module_id,
            qualified_name=qualified_name,
        )


class Callable(BaseModel):
    id: str
    symbol_id: str
    qualified_name: str
    is_async: bool = False
    owner_class_id: str | None = None

    @classmethod
    def create(
        cls,
        symbol_id: str,
        qualified_name: str,
        *,
        is_async: bool = False,
        owner_class_id: str | None = None,
    ) -> "Callable":
        return cls(
            id=stable_id("callable", qualified_name),
            symbol_id=symbol_id,
            qualified_name=qualified_name,
            is_async=is_async,
            owner_class_id=owner_class_id,
        )


class Class(BaseModel):
    id: str
    symbol_id: str
    qualified_name: str

    @classmethod
    def create(cls, symbol_id: str, qualified_name: str) -> "Class":
        return cls(
            id=stable_id("class", qualified_name),
            symbol_id=symbol_id,
            qualified_name=qualified_name,
        )


class EntryPoint(BaseModel):
    id: str
    kind: EntryKind
    target_callable_id: str
    label: str
    module_id: str | None = None

    @classmethod
    def create(
        cls,
        kind: EntryKind,
        target_callable_id: str,
        label: str,
        *,
        module_id: str | None = None,
    ) -> "EntryPoint":
        return cls(
            id=stable_id("entry", kind.value, label, target_callable_id),
            kind=kind,
            target_callable_id=target_callable_id,
            label=label,
            module_id=module_id,
        )


class Component(BaseModel):
    id: str
    name: str
    kind: str = "component"
    callable_ids: list[str] = Field(default_factory=list)
    class_ids: list[str] = Field(default_factory=list)
    module_ids: list[str] = Field(default_factory=list)

    @classmethod
    def create(cls, name: str) -> "Component":
        return cls(id=stable_id("component", name), name=name)


class ResourceBoundary(BaseModel):
    id: str
    name: str
    boundary_type: BoundaryType = BoundaryType.EXTERNAL_RESOURCE
    confidence: ConfidenceLevel = ConfidenceLevel.LOW

    @classmethod
    def create(
        cls,
        name: str,
        boundary_type: BoundaryType = BoundaryType.EXTERNAL_RESOURCE,
    ) -> "ResourceBoundary":
        return cls(
            id=stable_id("resource_boundary", boundary_type.value, name),
            name=name,
            boundary_type=boundary_type,
        )


class WiringPoint(BaseModel):
    id: str
    name: str
    module_id: str | None = None
    component_id: str | None = None

    @model_validator(mode="after")
    def validate_anchor(self) -> "WiringPoint":
        if not self.module_id and not self.component_id:
            raise ValueError("wiring point must reference a module_id or component_id")
        return self

    @classmethod
    def create(
        cls,
        name: str,
        *,
        module_id: str | None = None,
        component_id: str | None = None,
    ) -> "WiringPoint":
        return cls(
            id=stable_id("wiring_point", name, module_id or "", component_id or ""),
            name=name,
            module_id=module_id,
            component_id=component_id,
        )
