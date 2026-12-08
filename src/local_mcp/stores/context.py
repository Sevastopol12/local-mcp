from pathlib import Path

from local_mcp.errors import (
    ContextFileNotFoundError,
    InvalidPathError,
    StorageError,
)


class ContextStore:
    def __init__(self, directory: Path):
        self.directory = Path(directory)

    def read(self, name: str | None = None) -> dict[str, str]:
        try:
            root = self.directory.resolve()
            if not root.is_dir():
                raise StorageError(
                    "Context directory is missing or not a directory",
                    details={"operation": "read", "path": str(root)},
                )
            if name is None:
                return {
                    path.name: path.read_text(encoding="utf-8")
                    for path in sorted(root.glob("*.md"))
                }
            filename = name if name.lower().endswith(".md") else f"{name}.md"
            candidate = (root / filename).resolve()
            if not candidate.is_relative_to(root):
                raise InvalidPathError(
                    "Context name must be a file inside the context directory"
                )
            if not candidate.is_file():
                raise ContextFileNotFoundError(f"Context file {filename} was not found")
            return {candidate.name: candidate.read_text(encoding="utf-8")}
        except (OSError, UnicodeError) as exc:
            raise StorageError(
                "Could not read context",
                details={"operation": "read", "path": str(self.directory)},
            ) from exc
