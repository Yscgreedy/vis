from __future__ import annotations

from pathlib import Path

import libcst as cst
from libcst.metadata import MetadataWrapper, PositionProvider

from vis.frontend.facts import CallSiteFact, CallableFact, ClassFact, EntryPointFact, ModuleFacts


class _ModuleCollector(cst.CSTVisitor):
    METADATA_DEPENDENCIES = (PositionProvider,)

    def __init__(self, module_name: str, path: str) -> None:
        self.facts = ModuleFacts(module_name=module_name, path=path)
        self._class_stack: list[str] = []
        self._callable_stack: list[str] = []
        self._main_guard_depth = 0

    def visit_ClassDef(self, node: cst.ClassDef) -> None:
        qualified_name = self._qualified_name(node.name.value)
        position = self.get_metadata(PositionProvider, node)
        self.facts.classes.append(
            ClassFact(name=node.name.value, qualified_name=qualified_name, line=position.start.line)
        )
        self._class_stack.append(node.name.value)

    def leave_ClassDef(self, original_node: cst.ClassDef) -> None:
        self._class_stack.pop()

    def visit_FunctionDef(self, node: cst.FunctionDef) -> None:
        qualified_name = self._qualified_name(node.name.value)
        position = self.get_metadata(PositionProvider, node)
        owner_class = self._class_stack[-1] if self._class_stack else None
        self.facts.callables.append(
            CallableFact(
                name=node.name.value,
                qualified_name=qualified_name,
                line=position.start.line,
                is_async=node.asynchronous is not None,
                owner_class=owner_class,
            )
        )
        self._callable_stack.append(qualified_name)

    def leave_FunctionDef(self, original_node: cst.FunctionDef) -> None:
        self._callable_stack.pop()

    def visit_If(self, node: cst.If) -> None:
        if self._is_main_guard(node.test):
            self._main_guard_depth += 1

    def leave_If(self, original_node: cst.If) -> None:
        if self._is_main_guard(original_node.test):
            self._main_guard_depth -= 1

    def visit_Call(self, node: cst.Call) -> None:
        target_name, via_attribute = self._extract_call_target(node.func)
        if target_name is None:
            return

        position = self.get_metadata(PositionProvider, node)
        if self._main_guard_depth and not self._callable_stack:
            self.facts.entry_points.append(EntryPointFact(target_name=target_name, line=position.start.line))
            return

        self.facts.calls.append(
            CallSiteFact(
                source_qualified_name=self._callable_stack[-1] if self._callable_stack else None,
                target_name=target_name,
                line=position.start.line,
                via_attribute=via_attribute,
            )
        )

    def _qualified_name(self, name: str) -> str:
        parts: list[str] = [self.facts.module_name] if self.facts.module_name else []
        parts.extend(self._class_stack)
        parts.append(name)
        return ".".join(parts)

    def _extract_call_target(self, func: cst.BaseExpression) -> tuple[str | None, bool]:
        if isinstance(func, cst.Name):
            return func.value, False
        if isinstance(func, cst.Attribute) and isinstance(func.attr, cst.Name):
            return func.attr.value, True
        return None, False

    def _is_main_guard(self, test: cst.BaseExpression) -> bool:
        if not isinstance(test, cst.Comparison) or len(test.comparisons) != 1:
            return False
        comparison = test.comparisons[0]
        if not isinstance(comparison.operator, cst.Equal):
            return False
        left = test.left
        right = comparison.comparator
        return self._is_name_main(left) and self._is_dunder_main_literal(right)

    def _is_name_main(self, node: cst.BaseExpression) -> bool:
        return isinstance(node, cst.Name) and node.value == "__name__"

    def _is_dunder_main_literal(self, node: cst.BaseExpression) -> bool:
        if isinstance(node, cst.SimpleString):
            try:
                return node.evaluated_value == "__main__"
            except Exception:
                return False
        return False


class ModuleParser:
    def parse_module(self, *, module_name: str, path: str, source: str) -> ModuleFacts:
        module = cst.parse_module(source)
        wrapper = MetadataWrapper(module)
        collector = _ModuleCollector(module_name=module_name, path=path)
        wrapper.visit(collector)
        return collector.facts

    def parse_path(self, *, module_name: str, path: str) -> ModuleFacts:
        source = Path(path).read_text(encoding="utf-8")
        return self.parse_module(module_name=module_name, path=path, source=source)
