from fastmcp import FastMCP
from starlette.middleware import Middleware
from starlette.middleware.cors import CORSMiddleware

from local_mcp.settings import Settings
from local_mcp.tools.handlers import TaskTools
from local_mcp.tools.registry import register_tools


def create_server() -> FastMCP:
    mcp = FastMCP("open-mcp")
    register_tools(mcp, TaskTools)
    return mcp


def cors_middleware() -> list[Middleware]:
    return [
        Middleware(
            CORSMiddleware,
            allow_origins=True,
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
        middleware=cors_middleware(settings),
    )


if __name__ == "__main__":
    main()
