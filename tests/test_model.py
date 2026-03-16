from vis.model import AnalysisReport, Callable, Component, EdgeKind, EntryKind, Evidence, EvidenceKind, InteractionEdge, Mechanism, Module, Symbol


def test_model_objects_can_be_instantiated() -> None:
    module = Module.create(name="sample.app", path="sample/app.py")
    symbol = Symbol.create(name="main", module_id=module.id, qualified_name="sample.app.main")
    callable_node = Callable.create(symbol_id=symbol.id, qualified_name=symbol.qualified_name)
    component = Component.create(name="app")
    evidence = Evidence(kind=EvidenceKind.CALL_SITE, path="sample/app.py", line=3, detail="direct call")
    edge = InteractionEdge.create(
        callable_node.id,
        component.id,
        kind=EdgeKind.DEPEND_ON,
        mechanism=Mechanism.IMPORT_BINDING,
        evidence=[evidence],
    )
    report = AnalysisReport(
        repository="sample",
        modules=[module],
        symbols=[symbol],
        callables=[callable_node],
        components=[component],
        interaction_edges=[edge],
    )

    assert report.modules[0].name == "sample.app"
    assert report.interaction_edges[0].evidence[0].kind == EvidenceKind.CALL_SITE
    assert report.interaction_edges[0].evidence[0].path == "sample/app.py"


def test_entry_kind_values_are_stable() -> None:
    assert EntryKind.SCRIPT.value == "script"
    assert EntryKind.HTTP_ROUTE.value == "http_route"
