import inspect
from collections.abc import Awaitable, Callable
from typing import Any, cast


def describe_tool[F: Callable[..., object]](text: str) -> Callable[[F], F]:
    def mark(function: F) -> F:
        cast(Any, function).tool_description = text
        return function

    return mark


def discover_tools(
    instance: object,
) -> dict[str, tuple[Callable[..., Awaitable[Any]], str]]:
    discovered: dict[str, tuple[Callable[..., Awaitable[Any]], str]] = {}
    for name, method in inspect.getmembers(instance, predicate=inspect.ismethod):
        description = getattr(method, "tool_description", None)

        if isinstance(description, str):
            discovered[name] = (method, description)
    return discovered
