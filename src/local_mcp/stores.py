import os
import re
import secrets
import string
import tempfile
from pathlib import Path

from local_mcp.errors import (
    ContextFileNotFoundError,
    InvalidNameError,
    InvalidPathError,
    ReportNotFoundError,
    TaskNotFoundError,
)


class MarkdownStore:
    def __init__(self, directory: Path, preview_lines: int = 5, prefix: str = ""):
        self.directory = Path(directory)
        self.preview_lines = preview_lines
        self.prefix = prefix

    def _find(self, identifier: str) -> Path:
        matches = list(self.directory.glob(f"*-{identifier}.md"))
        if not matches:
            raise (
                ReportNotFoundError if self.prefix == "report_" else TaskNotFoundError
            )(f"No file found for id {identifier}")
        return matches[0]

    def create(self, name: str, content: str) -> tuple[str, Path]:
        if not re.fullmatch(r"[A-Za-z0-9_]+", name):
            raise InvalidNameError(
                "Name must contain only letters, numbers, and underscores"
            )

        while True:
            identifier = "".join(
                secrets.choice(string.ascii_lowercase + string.digits) for _ in range(4)
            )
            path = self.directory / f"{self.prefix}{name}-{identifier}.md"
            if not path.exists():
                self.write(path, content)
                return identifier, path

    def write(self, path: Path, content: str) -> None:

        fd, temporary = tempfile.mkstemp(dir=self.directory, suffix=".tmp")
        try:
            with os.fdopen(fd, "w", encoding="utf-8", newline="") as stream:
                stream.write(content)
            os.replace(temporary, path)
        finally:
            if os.path.exists(temporary):
                os.unlink(temporary)

    def read(self, identifier: str) -> str:
        return self._find(identifier).read_text(encoding="utf-8")

    def update(self, identifier: str, content: str) -> None:
        self.write(self._find(identifier), content)

    def delete(self, identifier: str) -> None:
        self._find(identifier).unlink()

    def list_tasks(self) -> list[dict[str, str]]:

        return [
            {
                "name": path.name,
                "id": path.stem.rsplit("-", 1)[-1],
                "preview": "\n".join(
                    path.read_text(encoding="utf-8").splitlines()[: self.preview_lines]
                ),
            }
            for path in sorted(self.directory.glob("*.md"))
        ]


class ContextStore:
    def __init__(self, directory: Path):
        self.directory = Path(directory)

    def read(self, name: str | None = None) -> dict[str, str]:

        if name is None:
            return {
                path.name: path.read_text(encoding="utf-8")
                for path in sorted(self.directory.glob("*.md"))
            }
        if "/" in name or "\\" in name or ".." in name:
            raise InvalidPathError("Context name must be a filename")
        filename = name if name.endswith(".md") else f"{name}.md"
        path = self.directory / filename
        if not path.is_file():
            raise ContextFileNotFoundError(f"Context file {filename} was not found")
        return {filename: path.read_text(encoding="utf-8")}
