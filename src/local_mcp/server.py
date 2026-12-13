from fastmcp import FastMCP

from local_mcp.bootup import register_agents
from local_mcp.errors import ReportNotFoundError, TaskNotFoundError
from local_mcp.settings import ServerSettings
from local_mcp.stores import ContextStore, MarkdownStore
from local_mcp.tools.agents.handler import AgentTools
from local_mcp.tools.git import GitTools
from local_mcp.tools.registry import register_tools
from local_mcp.tools.tasks import TaskTools
from local_mcp.workspace_paths import WorkspacePaths


def create_server(settings: ServerSettings | None = None) -> FastMCP:
    if settings is None:
        settings = ServerSettings.from_env()

    mcp = FastMCP("local-mcp")
    paths = WorkspacePaths.from_env()
    tasks_store = MarkdownStore(paths.tasks, not_found_error=TaskNotFoundError)
    reports_store = MarkdownStore(
        paths.reports, prefix="report_", not_found_error=ReportNotFoundError
    )
    context_store = ContextStore(paths.context)

    adapter = register_agents(paths.context, paths.agents_info)

    register_tools(
        mcp,
        TaskTools(
            tasks_store=tasks_store,
            reports_store=reports_store,
            context_store=context_store,
        ),
    )

    register_tools(
        mcp,
        GitTools(cwd=paths.workspace, exclude_patterns=settings.exclude_patterns),
    )

    register_tools(mcp, AgentTools(adapter, tasks_store))

    return mcp


def main() -> None:
    from dotenv import load_dotenv

    load_dotenv()

    create_server().run(transport="stdio")


if __name__ == "__main__":
    main()
