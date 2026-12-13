from typing import Annotated, Any

from pydantic import Field

from local_mcp.tools.agents.base import AgentBase
from local_mcp.tools.agents.settings import AgentSettings


class Opencode(AgentBase):
    """opencode"""

    def __init__(self, agent_settings: AgentSettings) -> None:
        self._cli = agent_settings.agent_cli
        self._cmd = agent_settings.agent_cmd
        self._sbx = agent_settings.agent_sbx

    async def find_and_execute(self, method: str, **kwargs: Any) -> Any:
        """Find and execute a method. Returns that method's output."""
        return await super().find_and_execute(method=method, **kwargs)

    async def _run_command(
        self, *args: str, json_output: bool = False
    ) -> dict[str, Any]:
        """
        Args:
            *args (str): Subcommand and arguments appended to `self.client`.
            json_output (bool, optional): Whether to parse stdout as JSON. Defaults to False.

        Returns:
            dict: Result dictionary containing:
                - `return_code` (int | None): Exit code of the process.
                - `content` (str | Any): Decoded stdout string, or parsed JSON data if `json_output=True` and parsing succeeds.
                - `warning` (str, optional): Error message if `json_output=True` and JSON decoding fails.
                - `error_message` (str, optional): Decoded stderr output if non-empty.
        """
        return await super()._run_command(*args, json_output=json_output)

    async def available_models(self) -> list[str]:
        """Return the model identifiers reported by the OpenCode CLI."""
        result = await self._run_command("models")
        if result["return_code"] != 0:
            return []

        content = result["content"]
        if not isinstance(content, str):
            return []

        return [model.strip() for model in content.splitlines() if model.strip()]

    async def list_sessions(self):
        """
        Returns:
            dict: Command output dictionary with keys `return_code` (int | None),
            `content` (Any | str), and optionally `warning` (str) and `error_message` (str).
        """
        return await self._run_command(
            "session", "list", "--format", "json", json_output=True
        )

    async def create_session(
        self,
        prompt: str,
        model_id: Annotated[
            str,
            Field(
                default="opencode/deepseek-v4.1-flash-free",
                description="model to starts the session with",
            ),
        ] = "opencode/deepseek-v4.1-flash-free",
        reasoning_effort: Annotated[
            str,
            Field(
                default="default",
                description="Model's reasoning effort",
            ),
        ] = "default",
    ):
        """
        Args:
            prompt (str): Prompt text passed to the new session.
            model_id (str, optional): Model identifier to start the session with.
                Defaults to `"opencode/deepseek-v4.1-flash-free"`.
            reasoning_effort (str, optional): Model reasoning effort level.
                Defaults to `"default"`.

        Returns:
            dict: Command output dictionary with keys `return_code` (int | None),
                `content` (str), and optionally `error_message` (str).
        """
        selected_model = model_id
        if reasoning_effort and reasoning_effort != "default":
            selected_model = f"{model_id}#{reasoning_effort}"
        args = ["--model", selected_model]
        args.append(prompt)
        return await self._run_command("run", *args)

    async def continue_session(self, session_id: str, prompt: str):
        """
        Args:
            session_id (str): Identifier of the session to continue.
            prompt (str): Prompt text to send to the session.

        Returns:
            dict: Command output dictionary with keys `return_code` (int | None),
                `content` (str), and optionally `error_message` (str).
        """
        return await self._run_command("--continue", session_id, prompt)

    async def retrieve_session_data(self, session_id: str):
        """
        Args:
            session_id (str): Identifier of the session to retrieve.

        Returns:
            dict: Command output dictionary with keys `return_code` (int | None),
                `content` (str), and optionally `error_message` (str).
        """
        return await self._run_command("export", session_id)

    async def discard_session(self, session_id: str):
        """
        Args:
            session_id (str): Identifier of the session to delete.

        Returns:
            dict: Command output dictionary with keys `return_code` (int | None),
                `content` (str), and optionally `error_message` (str).
        """
        return await self._run_command("delete", session_id)
