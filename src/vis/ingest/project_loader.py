from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


DEFAULT_EXCLUDES = {
    ".git",
    ".hg",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
    ".tox",
    ".venv",
    ".uv-cache",
    "__pycache__",
    "build",
    "dist",
}


@dataclass(slots=True)
class ProjectFile:
    path: Path
    module_name: str
    relative_path: str


class ProjectLoader:
    def __init__(self, root: Path) -> None:
        self.root = root.resolve()

    def discover_python_files(self) -> list[ProjectFile]:
        files: list[ProjectFile] = []
        for path in sorted(self.root.rglob("*.py")):
            if any(part in DEFAULT_EXCLUDES for part in path.parts):
                continue
            relative = path.relative_to(self.root)
            files.append(
                ProjectFile(
                    path=path,
                    module_name=self._module_name(relative),
                    relative_path=relative.as_posix(),
                )
            )
        return files

    def _module_name(self, relative: Path) -> str:
        if relative.name == "__init__.py":
            return ".".join(relative.with_suffix("").parts[:-1])
        return ".".join(relative.with_suffix("").parts)
