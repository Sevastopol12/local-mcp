import asyncio
import json
from abc import ABC, abstractmethod
from collections.abc import Callable
from typing import Annotated, Any

from pydantic import Field

from local_mcp.errors import AgentLaunchError
from local_mcp.tools.agents.settings import AgentSettings


class AgentBase(ABC):
    def __init__(self, agent_settings: AgentSettings) -> None:
        self._cli = agent_settings.agent_cli
        self._cmd = agent_settings.agent_cmd
        self._sbx = agent_settings.agent_sbx

    async def find_and_execute(self, method: str, **kwargs: Any) -> Any:
        """Look up an agent method by name and await its execution.

        Args:
            method: Name of the public method to invoke on this agent.
            **kwargs: Keyword arguments forwarded to the target method.

        Returns:
            The return value of the invoked method.

        Raises:
            AttributeError: If the method is private, missing, or not callable.
        """
        if method.startswith("_"):
            raise AttributeError(
                f"Method '{method}' is private and cannot be invoked dynamically."
            )

        method_callable: Callable[..., Any] | None = getattr(self, method, None)
        if method_callable is None or not callable(method_callable):
            raise AttributeError(
                f"No callable method named '{method}'. "
                "Use retrieve_context to inspect agent_info.md."
            )

        return await method_callable(**kwargs)

    async def _run_command(
        self,
        *args: str,
        json_output: bool = False,
    ) -> dict[str, Any]:
        """Execute a subcommand appended to `self.client_cmd`.

        Args:
            *args: Subcommand and arguments appended to `self.client_cmd`.
            json_output: Whether to parse stdout as JSON.

        Returns:
            A dictionary containing:
                - `return_code` (int | None): Exit code of the process.
                - `content` (Any): Decoded stdout string, or parsed JSON data if
                  `json_output=True` and parsing succeeds.
                - `warning` (str, optional): Error message if JSON parsing fails.
                - `error_message` (str, optional): Decoded stderr output if non-empty.
        """
        try:
            process = await asyncio.create_subprocess_exec(
                *self._cmd,
                *self._sbx,
                *self._cli,
                *args,
                stdin=asyncio.subprocess.DEVNULL,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
        except (OSError, NotImplementedError) as exc:
            raise AgentLaunchError(f"Could not launch agent process: {exc}") from exc

        stdout, stderr = await process.communicate()

        raw_stdout = stdout.decode(errors="replace").strip()
        result: dict[str, Any] = {
            "return_code": process.returncode,
            "content": raw_stdout,
        }

        if json_output:
            try:
                result["content"] = json.loads(raw_stdout)
            except json.JSONDecodeError as exc:
                result["warning"] = f"Failed to parse JSON output: {exc.msg}"

        if decoded_stderr := stderr.decode(errors="replace").strip():
            result["error_message"] = decoded_stderr

        return result

    @abstractmethod
    async def available_models(self) -> list[str]:
        """Return the models supported by this agent."""

    @abstractmethod
    async def create_session(
        self,
        prompt: Annotated[
            str,
            Field(description="Initial prompt to start the session with."),
        ],
        model_id: Annotated[
            str,
            Field(description="Model ID to start the session with."),
        ],
        reasoning_effort: Annotated[
            str,
            Field(description="Reasoning effort level for the model."),
        ],
    ) -> Any:
        """Create a new agent session with the given prompt and model settings."""
