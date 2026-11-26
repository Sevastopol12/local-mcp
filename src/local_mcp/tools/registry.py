import functools
import json
from collections.abc import Awaitable, Callable

from fastmcp import FastMCP
from fastmcp.exceptions import ToolError

from local_mcp.contracts import LocalMcpError
from local_mcp.tools.config_tools import discover_tools
from local_mcp.tools.handlers import TaskTools


def guarded[**P, R](function: Callable[P, Awaitable[R]]) -> Callable[P, Awaitable[R]]:
    @functools.wraps(function)
    async def execute(*arg: P.args, **kwargs: P.kwargs) -> R:
        try:
            return await function(*arg, **kwargs)
        except LocalMcpError as exc:
            raise ToolError(json.dumps(exc.to_payload(), sort_keys=True))

    return execute


def register_tools(mcp: FastMCP, tools: TaskTools):
    for tool_name, (tool_handler, tool_description) in discover_tools(tools).items():
        mcp.tool(name=tool_name, description=tool_description)(guarded(tool_handler))
