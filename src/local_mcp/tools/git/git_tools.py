from asyncio import create_subprocess_exec
from asyncio.subprocess import PIPE
from pathlib import Path
from typing import Literal

from local_mcp.errors import GitInputError
from local_mcp.tools.config_tools import describe_tool


class GitTools:
    def __init__(self, cwd: Path, exclude_patterns: tuple[str, ...] | None = None):
        self._cwd = cwd
        self._exclude_patterns = exclude_patterns or ()

    async def _run_command(self, cmd: list[str]):
        process = await create_subprocess_exec(
            *cmd, stdin=PIPE, stdout=PIPE, stderr=PIPE, cwd=self._cwd
        )
        stdout, stderr = await process.communicate()

        result = {
            "return_code": process.returncode,
            "content": stdout.decode().strip(),
        }

        if stderr:
            result["error_message"] = stderr.decode().strip()

        return result

    @describe_tool("Retrieve repo diffs")
    async def retrieve_repo_diff(self, args: list[str] | None = None):
        cmd = ["git", "diff"]

        if args:
            cmd.extend(
                [
                    "--",
                    *[
                        arg
                        for arg in args
                        if (Path(arg).is_dir() or Path(arg).is_file())
                    ],
                ]
            )
        else:
            cmd.extend(["."])

        cmd.extend(f":!{pattern}" for pattern in self._exclude_patterns)

        return await self._run_command(cmd)

    @describe_tool("Get commit history")
    async def retrieve_git_log(
        self,
        limit_count: int | None = None,
        search_message: str | None = None,
        search_code_changes: str | None = None,
        filter_by_date: str | None = None,
        code_search_mode: Literal["string", "regex"] | None = None,
    ):
        if search_code_changes is not None and code_search_mode is None:
            raise GitInputError(
                "search_code_changes requires code_search_mode.",
                details={"missing": "code_search_mode"},
            )

        if code_search_mode is not None and search_code_changes is None:
            raise GitInputError(
                "code_search_mode requires search_code_changes.",
                details={"missing": "search_code_changes"},
            )

        cmd = ["git", "log"]

        if limit_count:
            cmd.extend(["-n", str(limit_count)])

        if search_message is not None:
            cmd.append(f"--grep={search_message}")

        if search_code_changes is not None:
            flag = "-S" if code_search_mode == "string" else "-G"
            cmd.append(f"{flag}{search_code_changes}")

        if filter_by_date is not None:
            cmd.append(f"--since={filter_by_date}")

        return await self._run_command(cmd)
