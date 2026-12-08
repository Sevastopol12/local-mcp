import contextlib
import os
import re
import secrets
import string
import tempfile
from pathlib import Path

from local_mcp.errors import (
    AmbiguousTaskIdError,
    ContextFileNotFoundError,
    InvalidNameError,
    InvalidPathError,
    InvalidTaskIdError,
    ReportNotFoundError,
    StorageError,
    TaskNotFoundError,
)


def write_text_atomic(path: Path, content: str) -> None:
    try:
        temporary = ""
        file_descriptor, temporary = tempfile.mkstemp(dir=path.parent, suffix=".tmp")
        try:
            stream = os.fdopen(file_descriptor, "w", encoding="utf-8", newline="")
        except BaseException:
            os.close(file_descriptor)
            raise
        with stream:
            stream.write(content)
        os.replace(temporary, path)
    except (OSError, UnicodeError) as exc:
        raise StorageError(
            "Could not write stored file",
            details={"operation": "write", "path": str(path)},
        ) from exc
    finally:
        if temporary:
            with contextlib.suppress(FileNotFoundError):
                os.unlink(temporary)


class MarkdownStore:
    def __init__(
        self,
        directory: Path,
        preview_lines: int = 5,
        prefix: str = "",
        not_found_error: type[TaskNotFoundError]
        | type[ReportNotFoundError] = TaskNotFoundError,
    ):
        self.directory = Path(directory)
        self.preview_lines = preview_lines
        self.prefix = prefix
        self.not_found_error = not_found_error

    def path_for(self, name: str, identifier: str) -> Path:
        return self.directory / f"{self.prefix}{name}-{identifier}.md"

    def _find(self, identifier: str) -> Path:
        if not re.fullmatch(r"[a-z0-9]{4}", identifier):
            raise InvalidTaskIdError(
                "task_id must contain exactly four lowercase letters or digits."
            )
        try:
            matches = list(self.directory.glob(f"*-{identifier}.md"))
        except (OSError, UnicodeError) as exc:
            raise StorageError(
                "Could not find stored file",
                details={"operation": "glob", "path": str(self.directory)},
            ) from exc
        if not matches:
            raise self.not_found_error(f"No file found for id {identifier}")
        if len(matches) > 1:
            raise AmbiguousTaskIdError(f"Multiple files found for id {identifier}")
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
            path = self.path_for(name, identifier)
            try:
                descriptor = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o666)
            except FileExistsError:
                continue
            except OSError as exc:
                raise StorageError(
                    "Could not create stored file",
                    details={"operation": "create", "path": str(path)},
                ) from exc
            os.close(descriptor)
            try:
                self.write(path, content)
            except BaseException:
                with contextlib.suppress(FileNotFoundError):
                    path.unlink()
                raise
            return identifier, path

    def write(self, path: Path, content: str) -> None:
        write_text_atomic(path, content)

    def read(self, identifier: str) -> str:
        path = self._find(identifier)
        try:
            return path.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as exc:
            if isinstance(exc, FileNotFoundError):
                raise self.not_found_error(
                    f"No file found for id {identifier}"
                ) from exc
            raise StorageError(
                "Could not read stored file",
                details={"operation": "read", "path": str(path)},
            ) from exc

    def update(self, identifier: str, content: str) -> None:
        path = self._find(identifier)
        self.write(path, content)

    def delete(self, identifier: str) -> None:
        path = self._find(identifier)
        try:
            path.unlink()
        except FileNotFoundError as exc:
            raise self.not_found_error(f"No file found for id {identifier}") from exc
        except OSError as exc:
            raise StorageError(
                "Could not delete stored file",
                details={"operation": "delete", "path": str(path)},
            ) from exc

    def list_tasks(self) -> list[dict[str, str]]:
        try:
            paths = sorted(self.directory.glob("*.md"))
            return [
                {
                    "name": path.name,
                    "id": path.stem.rsplit("-", 1)[-1],
                    "preview": "\n".join(
                        path.read_text(encoding="utf-8").splitlines()[
                            : self.preview_lines
                        ]
                    ),
                }
                for path in paths
            ]
        except (OSError, UnicodeError) as exc:
            raise StorageError(
                "Could not list stored files",
                details={"operation": "list", "path": str(self.directory)},
            ) from exc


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
