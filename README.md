## vis

Static interaction analysis for a single Python service or repository.

### Development

```powershell
uv sync --group dev
uv run vis --help
uv run pytest
```

### Implemented in v0.1

- repository scanning for local Python files
- module discovery from filesystem paths
- LibCST-based extraction of classes, functions, methods, direct call sites
- script entry detection from `if __name__ == "__main__"` blocks
- direct interaction edges for same-module calls and uniquely resolvable repo-local calls
- constructor-call detection for locally defined classes
- module-backed component aggregation
- runnable CLI commands: `scan`, `entries`, `graph`, `component`, `export`
- JSON export of the current `AnalysisReport`
- automated tests covering CLI, model defaults, and end-to-end prototype analysis

### Not implemented yet

- robust import resolution across modules
- framework entry detection for FastAPI, Flask, Celery, etc.
- external resource boundaries such as HTTP, DB, file IO inference
- confidence scoring beyond fixed defaults
- Mermaid/DOT export
- advanced component inference beyond module grouping
- cross-language or runtime-assisted analysis

### Current CLI

```powershell
uv run vis scan .
uv run vis entries .
uv run vis graph .
uv run vis component app --path samples\mini_service
uv run vis export .
```

### Current analysis scope

This first version intentionally stays narrow so it remains stable and testable. It only resolves direct local calls that can be identified statically from the same repository snapshot, with limited fallback to uniquely named repo-local targets.
