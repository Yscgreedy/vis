from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(slots=True)
class ClassFact:
    name: str
    qualified_name: str
    line: int | None


@dataclass(slots=True)
class CallableFact:
    name: str
    qualified_name: str
    line: int | None
    is_async: bool = False
    owner_class: str | None = None


@dataclass(slots=True)
class CallSiteFact:
    source_qualified_name: str | None
    target_name: str
    line: int | None
    via_attribute: bool = False


@dataclass(slots=True)
class EntryPointFact:
    target_name: str
    line: int | None


@dataclass(slots=True)
class ModuleFacts:
    module_name: str
    path: str
    classes: list[ClassFact] = field(default_factory=list)
    callables: list[CallableFact] = field(default_factory=list)
    calls: list[CallSiteFact] = field(default_factory=list)
    entry_points: list[EntryPointFact] = field(default_factory=list)
