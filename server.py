from fastmcp import FastMCP
from starlette.middleware import Middleware
from starlette.middleware.cors import CORSMiddleware

from local_mcp.settings import Settings
from local_mcp.stores import ContextStore, MarkdownStore
from local_mcp.tools.handlers import TaskTools
from local_mcp.tools.registry import register_tools
from local_mcp.workspace_paths import WorkspacePaths


def create_server() -> FastMCP:
    mcp = FastMCP("open-mcp")
    paths = WorkspacePaths.from_env()
    tasks = MarkdownStore(paths.tasks)
    reports = MarkdownStore(paths.reports)
    context = ContextStore(paths.context)
    register_tools(mcp, TaskTools(tasks, reports, context))
    return mcp


def cors_middleware() -> list[Middleware]:
    return [
        Middleware(
            CORSMiddleware,
            allow_origins=["*"],
            allow_methods=["*"],
            allow_headers=["*"],
            allow_credentials=False,
        )
    ]


def main() -> None:
    settings = Settings.from_env()
    create_server().run(
        transport="http",
        host=settings.server_host,
        port=settings.server_port,
        middleware=cors_middleware(),
    )


if __name__ == "__main__":
    main()
