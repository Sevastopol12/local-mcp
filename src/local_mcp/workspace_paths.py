import os
from pathlib import Path
from typing import Self

from dotenv import load_dotenv

from local_mcp.errors import ConfigurationError


class WorkspacePaths:
    def __init__(self, workspace: Path, context: Path, tasks: Path, reports: Path):
        self.workspace = workspace
        self.context = context
        self.tasks = tasks
        self.reports = reports

    @classmethod
    def from_env(cls) -> Self:
        load_dotenv()
        names = ("WORKSPACE_DIR", "CONTEXT_DIR", "TASKS_DIR", "REPORTS_DIR")
        missing = [name for name in names if not os.environ.get(name, "").strip()]
        if missing:
            raise ConfigurationError(
                "Missing workspace configuration",
                details={name: "required" for name in missing},
            )
        root = Path(os.environ["WORKSPACE_DIR"]).expanduser()

        def resolve(key: str) -> Path:
            path = Path(os.environ[key]).expanduser()
            if not path.exists():
                path.mkdir(parents=True, exist_ok=True)
            return path if path.is_absolute() else root / path

        return cls(
            root, resolve("CONTEXT_DIR"), resolve("TASKS_DIR"), resolve("REPORTS_DIR")
        )
