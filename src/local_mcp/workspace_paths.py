import os
from pathlib import Path
from typing import Self

from local_mcp.errors import ConfigurationError


class WorkspacePaths:
    def __init__(
        self,
        workspace: Path,
        context: Path,
        tasks: Path,
        reports: Path,
        agents_info: Path,
    ):
        self.workspace = workspace
        self.context = context
        self.tasks = tasks
        self.reports = reports
        self.agents_info = agents_info

    @classmethod
    def from_env(cls) -> Self:
        names = (
            "WORKSPACE_DIR",
            "CONTEXT_DIR",
            "TASKS_DIR",
            "REPORTS_DIR",
            "AGENTS_INFO",
        )
        missing = [name for name in names if not os.environ.get(name, "").strip()]
        if missing:
            raise ConfigurationError(
                "Missing workspace configuration",
                details={name: "required" for name in missing},
            )

        root = Path(os.environ["WORKSPACE_DIR"]).expanduser().resolve()

        def parse(key: str) -> Path:
            path = Path(os.environ[key]).expanduser()
            if path.is_absolute():
                return path.resolve()
            return (root / path).resolve()

        context = parse("CONTEXT_DIR")
        tasks = parse("TASKS_DIR")
        reports = parse("REPORTS_DIR")
        agents_info = parse("AGENTS_INFO")

        cls._ensure_directory("WORKSPACE_DIR", root)
        cls._ensure_directory("CONTEXT_DIR", context)
        cls._ensure_directory("TASKS_DIR", tasks)
        cls._ensure_directory("REPORTS_DIR", reports)
        cls._ensure_directory("AGENTS_INFO", agents_info.parent)

        return cls(root, context, tasks, reports, agents_info)

    @staticmethod
    def _ensure_directory(key: str, path: Path) -> None:
        try:
            path.mkdir(parents=True, exist_ok=True)
        except OSError as exc:
            raise ConfigurationError(
                "Could not create workspace directory",
                details={"key": key, "path": str(path)},
            ) from exc
        if not path.is_dir():
            raise ConfigurationError(
                "Workspace path is not a directory",
                details={"key": key, "path": str(path)},
            )
        if not os.access(path, os.W_OK | os.X_OK):
            raise ConfigurationError(
                "Workspace path is not writable",
                details={"key": key, "path": str(path)},
            )
