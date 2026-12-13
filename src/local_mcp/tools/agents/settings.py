from typing import Self

from pydantic import BaseModel

from local_mcp.errors import AgentConfigurationError


class AgentSettings(BaseModel):
    agent_cli: list[str]
    agent_cmd: list[str]
    agent_sbx: list[str]

    @classmethod
    def from_env(cls, agent: str) -> Self:
        from os import environ
        from typing import cast

        def _parse_cmd(key: str, value: str) -> list[str]:
            from json import JSONDecodeError, loads

            if value.startswith("["):
                try:
                    parsed: object = loads(value)
                except JSONDecodeError as exc:
                    raise AgentConfigurationError(
                        "Invalid agent configuration",
                        details={
                            "agent": agent,
                            "key": key,
                            "reason": "invalid_json",
                        },
                    ) from exc
            else:
                parsed = [value]
            try:
                if not isinstance(parsed, list):
                    raise TypeError("value is not a list")
                items = cast(list[object], parsed)
                if not items:
                    raise ValueError("command list is empty")
                if not all(isinstance(item, str) for item in items):
                    raise ValueError("command list contains non-string items")
            except (TypeError, ValueError) as exc:
                raise AgentConfigurationError(
                    "Invalid agent configuration",
                    details={
                        "agent": agent,
                        "key": key,
                        "reason": str(exc),
                    },
                ) from exc
            return [
                item
                for item in cast(list[object], parsed)
                if isinstance(item, str)
            ]

        agent = agent.strip()
        try:
            if not agent:
                raise ValueError("agent name is empty")
            keys = (
                f"{agent}_cli".upper(),
                f"{agent}_cmd".upper(),
                f"{agent}_sbx".upper(),
            )
            missing = [key for key in keys if not environ.get(key, "").strip()]
            if missing:
                raise KeyError(", ".join(missing))
            return cls(
                agent_cli=_parse_cmd(keys[0], environ[keys[0]].strip()),
                agent_cmd=_parse_cmd(keys[1], environ[keys[1]].strip()),
                agent_sbx=_parse_cmd(keys[2], environ[keys[2]].strip()),
            )
        except (KeyError, ValueError) as exc:
            raise AgentConfigurationError(
                "Invalid agent configuration",
                details={"agent": agent, "reason": str(exc)},
            ) from exc
