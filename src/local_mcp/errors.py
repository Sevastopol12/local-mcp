from collections.abc import Mapping


class LocalMcpError(Exception):
    code = "open_mcp_error"

    def __init__(
        self, message: str, *, details: Mapping[str, str] | None = None
    ) -> None:
        super().__init__(message)
        self.message = message
        self.details = dict(details or {})

    def to_payload(self) -> dict[str, object]:
        return {"code": self.code, "message": self.message, "details": self.details}


class ConfigurationError(LocalMcpError):
    code = "configuration_error"


class TaskNotFoundError(LocalMcpError):
    code = "task_not_found"


class ReportNotFoundError(LocalMcpError):
    code = "report_not_found"


class ContextFileNotFoundError(LocalMcpError):
    code = "context_file_not_found"


class InvalidNameError(LocalMcpError):
    code = "invalid_name"


class InvalidPathError(LocalMcpError):
    code = "invalid_path"
