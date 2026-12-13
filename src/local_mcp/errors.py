from collections.abc import Mapping


class LocalMcpError(Exception):
    code = "local_mcp_error"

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


class StorageError(LocalMcpError):
    code = "storage_error"


class AgentConfigurationError(LocalMcpError):
    code = "agent_configuration_error"


class AmbiguousTaskIdError(LocalMcpError):
    code = "ambiguous_task_id"


class UnexpectedToolError(LocalMcpError):
    code = "unexpected_tool_error"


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


class AgentInputError(LocalMcpError):
    code = "agent_input_required"


class InvalidTaskIdError(LocalMcpError):
    code = "invalid_task_id"


class AgentNotRegisteredError(LocalMcpError):
    code = "agent_not_registered"


class AgentLaunchError(LocalMcpError):
    code = "agent_launch_error"


class GitInputError(LocalMcpError):
    code = "git_input_error"
