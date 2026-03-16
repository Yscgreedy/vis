from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from vis.frontend import CallSiteFact, ModuleFacts, ModuleParser
from vis.ingest import ProjectLoader
from vis.model import (
    AnalysisReport,
    Callable,
    Class,
    Component,
    ConfidenceLevel,
    EdgeKind,
    EntryKind,
    EntryPoint,
    Evidence,
    EvidenceKind,
    InteractionEdge,
    Mechanism,
    Module,
    Symbol,
    SyncMode,
)


@dataclass(slots=True)
class AnalysisEngine:
    root: Path

    def build_report(self) -> AnalysisReport:
        root = self.root.resolve()
        loader = ProjectLoader(root)
        parser = ModuleParser()

        report = AnalysisReport(repository=root.name)
        callables_by_qualified_name: dict[str, Callable] = {}
        callables_by_name: dict[str, list[Callable]] = {}
        classes_by_name: dict[str, list[Class]] = {}
        facts_by_module_id: dict[str, ModuleFacts] = {}
        module_name_by_id: dict[str, str] = {}
        module_path_by_id: dict[str, str] = {}

        for project_file in loader.discover_python_files():
            module = Module.create(name=project_file.module_name, path=project_file.relative_path)
            report.modules.append(module)
            module_name_by_id[module.id] = project_file.module_name
            module_path_by_id[module.id] = project_file.relative_path

            facts = parser.parse_path(module_name=project_file.module_name, path=str(project_file.path))
            facts_by_module_id[module.id] = facts

            component_name = project_file.module_name or project_file.relative_path
            component = Component.create(name=component_name)
            component.module_ids.append(module.id)
            report.components.append(component)

            classes_in_module: dict[str, Class] = {}
            for class_fact in facts.classes:
                symbol = Symbol.create(
                    name=class_fact.name,
                    module_id=module.id,
                    qualified_name=class_fact.qualified_name,
                )
                class_node = Class.create(symbol_id=symbol.id, qualified_name=class_fact.qualified_name)
                report.symbols.append(symbol)
                report.classes.append(class_node)
                component.class_ids.append(class_node.id)
                classes_by_name.setdefault(class_fact.name, []).append(class_node)
                classes_in_module[class_fact.name] = class_node

            for callable_fact in facts.callables:
                symbol = Symbol.create(
                    name=callable_fact.name,
                    module_id=module.id,
                    qualified_name=callable_fact.qualified_name,
                )
                callable_node = Callable.create(
                    symbol_id=symbol.id,
                    qualified_name=callable_fact.qualified_name,
                    is_async=callable_fact.is_async,
                    owner_class_id=classes_in_module.get(callable_fact.owner_class).id if callable_fact.owner_class in classes_in_module else None,
                )
                report.symbols.append(symbol)
                report.callables.append(callable_node)
                component.callable_ids.append(callable_node.id)
                callables_by_qualified_name[callable_fact.qualified_name] = callable_node
                callables_by_name.setdefault(callable_fact.name, []).append(callable_node)

        self._attach_entry_points(report, facts_by_module_id, module_name_by_id, callables_by_name)
        self._attach_call_edges(
            report,
            facts_by_module_id,
            module_name_by_id,
            module_path_by_id,
            callables_by_qualified_name,
            callables_by_name,
            classes_by_name,
        )
        self._attach_component_edges(report)
        return report

    def _attach_entry_points(
        self,
        report: AnalysisReport,
        facts_by_module_id: dict[str, ModuleFacts],
        module_name_by_id: dict[str, str],
        callables_by_name: dict[str, list[Callable]],
    ) -> None:
        for module in report.modules:
            facts = facts_by_module_id[module.id]
            module_name = module_name_by_id[module.id]
            for entry_fact in facts.entry_points:
                target = self._prefer_local_callable(callables_by_name.get(entry_fact.target_name, []), module_name)
                if target is None:
                    continue
                report.entry_points.append(
                    EntryPoint.create(
                        kind=EntryKind.SCRIPT,
                        target_callable_id=target.id,
                        label=f"{module_name or module.path}:{entry_fact.target_name}",
                        module_id=module.id,
                    )
                )

    def _attach_call_edges(
        self,
        report: AnalysisReport,
        facts_by_module_id: dict[str, ModuleFacts],
        module_name_by_id: dict[str, str],
        module_path_by_id: dict[str, str],
        callables_by_qualified_name: dict[str, Callable],
        callables_by_name: dict[str, list[Callable]],
        classes_by_name: dict[str, list[Class]],
    ) -> None:
        seen_edges: set[str] = set()
        for module in report.modules:
            facts = facts_by_module_id[module.id]
            module_name = module_name_by_id[module.id]
            module_path = module_path_by_id[module.id]
            for call_fact in facts.calls:
                if call_fact.source_qualified_name is None:
                    continue
                source = callables_by_qualified_name.get(call_fact.source_qualified_name)
                if source is None:
                    continue

                edge = self._resolve_call_edge(module_name, module_path, source.id, call_fact, callables_by_name, classes_by_name)
                if edge is None or edge.id in seen_edges:
                    continue
                seen_edges.add(edge.id)
                report.interaction_edges.append(edge)

    def _resolve_call_edge(
        self,
        module_name: str,
        module_path: str,
        source_id: str,
        call_fact: CallSiteFact,
        callables_by_name: dict[str, list[Callable]],
        classes_by_name: dict[str, list[Class]],
    ) -> InteractionEdge | None:
        evidence = [
            Evidence(
                kind=EvidenceKind.CALL_SITE,
                path=module_path,
                line=call_fact.line,
                detail=f"direct call to {call_fact.target_name}",
                confidence=ConfidenceLevel.MEDIUM,
            )
        ]

        local_callable = self._prefer_local_callable(callables_by_name.get(call_fact.target_name, []), module_name)
        if local_callable is not None:
            mechanism = Mechanism.PYTHON_METHOD_CALL if call_fact.via_attribute else Mechanism.PYTHON_FUNCTION_CALL
            return InteractionEdge.create(
                source_id,
                local_callable.id,
                kind=EdgeKind.INVOKE,
                mechanism=mechanism,
                sync_mode=SyncMode.UNKNOWN if local_callable.is_async else SyncMode.SYNC,
                evidence=evidence,
            )

        local_class = self._prefer_local_class(classes_by_name.get(call_fact.target_name, []), module_name)
        if local_class is not None:
            return InteractionEdge.create(
                source_id,
                local_class.id,
                kind=EdgeKind.INSTANTIATE,
                mechanism=Mechanism.CONSTRUCTOR_CALL,
                sync_mode=SyncMode.SYNC,
                evidence=evidence,
            )

        return None

    def _attach_component_edges(self, report: AnalysisReport) -> None:
        component_by_member: dict[str, Component] = {}
        for component in report.components:
            for member_id in [*component.class_ids, *component.callable_ids]:
                component_by_member[member_id] = component

        seen_component_edges: set[str] = set()
        for edge in list(report.interaction_edges):
            source_component = component_by_member.get(edge.source)
            target_component = component_by_member.get(edge.target)
            if source_component is None or target_component is None or source_component.id == target_component.id:
                continue
            component_edge = InteractionEdge.create(
                source_component.id,
                target_component.id,
                kind=EdgeKind.DEPEND_ON,
                mechanism=edge.mechanism,
                evidence=edge.evidence,
            )
            if component_edge.id in seen_component_edges:
                continue
            seen_component_edges.add(component_edge.id)
            report.interaction_edges.append(component_edge)

    def _prefer_local_callable(self, candidates: list[Callable], module_name: str) -> Callable | None:
        if not candidates:
            return None
        local = [candidate for candidate in candidates if self._belongs_to_module(candidate.qualified_name, module_name)]
        if local:
            return local[0]
        if len(candidates) == 1:
            return candidates[0]
        return None

    def _prefer_local_class(self, candidates: list[Class], module_name: str) -> Class | None:
        if not candidates:
            return None
        local = [candidate for candidate in candidates if self._belongs_to_module(candidate.qualified_name, module_name)]
        if local:
            return local[0]
        if len(candidates) == 1:
            return candidates[0]
        return None

    def _belongs_to_module(self, qualified_name: str, module_name: str) -> bool:
        if not module_name:
            return "." not in qualified_name
        return qualified_name == module_name or qualified_name.startswith(f"{module_name}.")
