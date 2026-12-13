from typing import Annotated

from pydantic import Field

from local_mcp.tools.agents.base import AgentBase
from local_mcp.tools.agents.settings import AgentSettings


class Codex(AgentBase):
    """codex"""

    def __init__(self, agent_settings: AgentSettings) -> None:
        self._cli = agent_settings.agent_cli
        self._cmd = agent_settings.agent_cmd
        self._sbx = agent_settings.agent_sbx

    async def find_and_execute(self, method: str, **kwargs):
        """Find and execute a method. Returns that method's output."""
        return await super().find_and_execute(method=method, **kwargs)

    async def _run_command(self, *args, json_output=False):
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

    async def available_models(self):
        """
        Returns:
            str: Comma-separated names of the available free-plan models.
        """
        return "gpt-6-luna, gpt-5.6-luna"

    async def create_session(
        self,
        prompt: str,
        model_id: Annotated[
            str,
            Field(
                default="gpt-6-luna",
                description="model to starts the session with",
            ),
        ] = "gpt-6-luna",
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
                Defaults to `"GPT-6-Luna"`.
            reasoning_effort (str, optional): Model reasoning effort level.
                Defaults to `"default"`.

        Returns:
            dict: Command output dictionary with keys `return_code` (int | None),
                `content` (str), and optionally `error_message` (str).
        """
        args = ["--model", model_id]
        if reasoning_effort and reasoning_effort != "default":
            args.extend(["-c", f"model_reasoning_effort={reasoning_effort}"])
        args.extend(["--sandbox", "workspace-write", "--", prompt])
        return await self._run_command("exec", *args)
