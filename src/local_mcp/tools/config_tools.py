import inspect
from collections.abc import Callable

ATTRIBUTE = "tool_description"


def describe_tool[F: Callable[..., object]](text: str) -> Callable[[F], F]:
    def mark(function: F) -> F:
        setattr(function, ATTRIBUTE, text)
        return function

    return mark


def discover_tools(instance: object) -> dict[str, tuple[Callable, str]]:
    discovered: dict[str, tuple[Callable, str]] = {}
    for name, method in inspect.getmembers(instance, predicate=inspect.ismethod):
        description = getattr(method, ATTRIBUTE, None)

        if description is not None:
            discovered[name] = (method, description)
    return discovered
