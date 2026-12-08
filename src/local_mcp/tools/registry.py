import functools
import json
from collections.abc import Awaitable, Callable

from fastmcp import FastMCP
from fastmcp.exceptions import ToolError

from local_mcp.errors import LocalMcpError, UnexpectedToolError
from local_mcp.tools.config_tools import discover_tools


def guarded[**P, R](function: Callable[P, Awaitable[R]]) -> Callable[P, Awaitable[R]]:
    @functools.wraps(function)
    async def execute(*arg: P.args, **kwargs: P.kwargs) -> R:
        try:
            return await function(*arg, **kwargs)
        except LocalMcpError as exc:
            raise ToolError(json.dumps(exc.to_payload(), sort_keys=True)) from exc
        except Exception as exc:
            error = UnexpectedToolError("Tool execution failed")
            raise ToolError(json.dumps(error.to_payload(), sort_keys=True)) from exc

    return execute


def register_tools(mcp: FastMCP, tools: object) -> None:
    for tool_name, (tool_handler, tool_description) in discover_tools(tools).items():
        mcp.tool(name=tool_name, description=tool_description)(guarded(tool_handler))
