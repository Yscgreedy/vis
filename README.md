## vis

Static interaction analysis for a single Python service or repository.

### Development

```powershell
uv sync --group dev
uv run vis --help
uv run pytest
```

### Current status

This repository is initialized with the first prototype scaffold:

- package layout under `src/vis`
- core Pydantic domain schema in `vis.model`
- Typer-based CLI placeholders
- test and sample directories for follow-up iterations
