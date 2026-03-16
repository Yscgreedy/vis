# AGENTS.md

## Project Goal

This project is a Python static analysis tool for a single-service, single-language Python process.

The primary product goal is:

- start from one or more software entry points
- trace reachable component interactions statically
- build a structured interaction graph
- export AI-friendly, standardized output rather than only human-facing diagrams

The tool is not a generic linter and not a full program verifier.
The near-term focus is static structure discovery for Python codebases.

## Current Scope

The current discussion has aligned on the following MVP scope:

- analyze one Python service/repository at a time
- use static analysis only
- prioritize entry-point-to-component interaction discovery
- model component interactions as structured schema
- support confidence and evidence on inferred relationships

Out of scope for the first version:

- runtime tracing
- distributed tracing
- cross-language analysis
- full plugin ecosystem
- persistent graph database

## Design Principles

- Prefer AI-consumable structured output over visualization-first design.
- Keep syntax extraction and semantic abstraction separate.
- Treat `Component` and `InteractionEdge` as product concepts, not just AST artifacts.
- Every important inferred relationship should preserve evidence and confidence.
- First optimize for correctness of abstraction and iteration speed, not maximum performance.
- Build the implementation so that Python-only analysis is the first target, while the schema remains extensible to async and cross-boundary interactions.

## Core Domain Objects

The static model should at minimum support these concepts:

- `EntryPoint`
- `Module`
- `Symbol`
- `Callable`
- `Class`
- `Component`
- `InteractionEdge`
- `ResourceBoundary`
- `WiringPoint`
- `Evidence`
- `AnalysisReport`

### Modeling guidance

- Syntax-level units are extracted directly from source and metadata:
  - modules
  - imports
  - classes
  - functions and methods
  - decorators
  - call sites
- Semantic-level units are derived for AI consumption:
  - entry points
  - components
  - resource boundaries
  - wiring points
  - component-to-component interaction edges

## InteractionEdge Guidance

`InteractionEdge` should represent interaction semantics first, not only Python call syntax.

For the MVP:

- implementation may focus on Python in-process static relationships
- schema should remain extensible to sync, async, external-resource, and future cross-boundary interactions

Recommended conceptual fields:

- `source`
- `target`
- `kind`
- `mechanism`
- `sync_mode`
- `boundary_type`
- `confidence`
- `status`
- `evidence`

Recommended initial `kind` values:

- `invoke`
- `instantiate`
- `register`
- `read`
- `write`
- `depend_on`

Recommended initial `mechanism` values:

- `python_function_call`
- `python_method_call`
- `constructor_call`
- `decorator_registration`
- `import_binding`
- `db_access`
- `http_call`
- `file_io`

Recommended initial `boundary_type` values:

- `in_process`
- `external_resource`

## Implementation Language And Tooling

Use Python as the implementation language.

Reasons:

- best iteration speed for a research-heavy MVP
- strongest fit with Python static analysis ecosystem
- easiest path for AI-oriented data processing and evaluation workflows

Use `uv` for package management and environment workflow.

## Recommended Libraries

Prefer these libraries unless there is a strong reason to change:

- `libcst`
  - primary parsing frontend
  - source-preserving CST and metadata providers
- `pydantic`
  - domain schema and JSON schema export
- `networkx`
  - graph assembly and graph queries
- `typer`
  - CLI interface
- `rich`
  - terminal rendering
- `pytest`
  - test framework

Use these as secondary or later-stage options:

- `astroid`
  - supplemental inference where useful
- `orjson`
  - faster export for large payloads
- `graphviz` or `pygraphviz`
  - optional visualization/export layer

Avoid over-integrating heavyweight analysis systems too early.
Do not introduce `mypy` as a core embedded engine unless a concrete need emerges.

## Module Breakdown

The codebase should be organized around clear stages from source ingestion to AI-facing output.

### `ingest`

Responsibility:

- scan the repository
- identify Python package roots
- collect candidate files and modules
- apply include/exclude rules
- read project-level configuration relevant to analysis

Should own:

- path discovery
- package/module name resolution
- repository manifest loading
- analysis target selection

Should not own:

- AST/CST parsing
- semantic graph building

Potential submodules:

- `project_loader.py`
- `path_filter.py`
- `module_locator.py`
- `config.py`

### `frontend`

Responsibility:

- parse source files
- extract syntax-level facts
- attach metadata needed for downstream resolution

Should own:

- LibCST parsing
- extraction of imports, classes, functions, methods, decorators, call sites
- basic symbol tables available directly from frontend metadata

Should not own:

- final component inference
- graph-level aggregation

Potential submodules:

- `parser.py`
- `collectors/`
- `metadata.py`
- `facts.py`

### `resolver`

Responsibility:

- resolve syntax-level facts into likely semantic relationships
- connect call sites to symbols/components where possible
- assign confidence and evidence to inferred links

Should own:

- import alias resolution
- callable target resolution
- class/method ownership resolution
- entry point detection
- wiring point recognition
- resource boundary detection

Should not own:

- user-facing export formatting

Potential submodules:

- `imports.py`
- `symbols.py`
- `entries.py`
- `components.py`
- `edges.py`
- `confidence.py`

### `model`

Responsibility:

- define the canonical domain schema used internally and externally

Should own:

- Pydantic models for all domain objects
- enums and validation rules
- stable IDs
- schema versioning

Must stay independent from:

- CLI formatting
- framework-specific detection logic

Potential submodules:

- `nodes.py`
- `edges.py`
- `evidence.py`
- `report.py`
- `ids.py`
- `enums.py`

### `graph`

Responsibility:

- assemble resolved domain objects into queryable graph structures
- provide graph traversal and summarization operations

Should own:

- function-to-component aggregation
- component interaction graph creation
- entry-point reachability queries
- pruning/filtering by confidence
- graph summaries for downstream export

Potential submodules:

- `builder.py`
- `queries.py`
- `reachability.py`
- `summaries.py`

### `export`

Responsibility:

- convert internal graph/model output into external representations

Should own:

- JSON export
- JSON schema export
- Mermaid export
- DOT export
- compact AI context export

Should not own:

- primary analysis decisions

Potential submodules:

- `json_exporter.py`
- `mermaid.py`
- `dot.py`
- `ai_context.py`

### `rules`

Responsibility:

- hold framework- or convention-specific recognition logic

Examples:

- FastAPI route entry discovery
- Flask route binding detection
- Celery task entry detection
- SQLAlchemy repository/resource heuristics

Rules should adapt the generic engine, not replace it.

Potential submodules:

- `fastapi.py`
- `flask.py`
- `celery.py`
- `sqlalchemy.py`

### `cli`

Responsibility:

- expose the tool as a usable command-line interface

Expected early commands:

- `scan`
- `entries`
- `graph`
- `component`
- `export`

Should keep business logic thin and delegate to internal services.

### `utils`

Responsibility:

- shared helpers that do not belong to a domain-specific package

Keep this small.
Do not dump unresolved architecture into `utils`.

## Recommended Source Layout

When scaffolding the project, prefer this layout:

```text
src/vis/
  cli/
  ingest/
  frontend/
  resolver/
  model/
  graph/
  export/
  rules/
  utils/
tests/
samples/
```

## Suggested Build Order

Implement in this sequence unless a concrete reason appears to deviate:

1. `model`
2. `frontend`
3. `resolver`
4. `graph`
5. `export`
6. `cli`
7. `rules`

Rationale:

- the product risk is primarily in schema and abstraction quality
- parser output alone is not enough
- export and CLI should sit on top of a stable internal model

## Testing Strategy

Testing should center around fixture repositories and golden outputs.

Prioritize:

- unit tests for schema and ID stability
- parser/collector tests on focused source snippets
- resolver tests on known Python patterns
- graph tests for reachability and aggregation
- golden tests for exported JSON/Mermaid output

Use `samples/` to hold representative mini-projects covering:

- simple script entry points
- package/module imports
- class-based services
- decorators and route registration
- async functions
- external resource access patterns

## Near-Term Build Priorities

The next implementation steps should generally follow this order:

1. scaffold the `uv` project
2. create the `model` package and core schema
3. create a minimal `frontend` that extracts modules, callables, and call sites
4. implement a first `resolver` pass for entry points and direct call edges
5. aggregate to component-level graph
6. export a compact JSON representation for AI/tool consumption

## Collaboration Notes

When evolving the system:

- do not let visualization concerns distort the schema
- do not collapse evidence/confidence into plain strings
- keep MVP decisions reversible
- prefer explicit enums and typed models over ad hoc dictionaries
- keep Python-only assumptions isolated so later expansion is possible
