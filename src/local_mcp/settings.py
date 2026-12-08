import logging
from typing import Self

from pydantic import BaseModel, ValidationError

from local_mcp.errors import ConfigurationError


class ServerSettings(BaseModel):
    server_host: str | None = None
    server_port: int | None = None
    exclude_patterns: tuple[str, ...] = ()

    @classmethod
    def from_env(cls) -> Self:
        logger = logging.getLogger(__name__)
        from json import dumps
        from os import environ

        def _parse_args(key: str, value: str):
            if not value:
                return None

            from json import JSONDecodeError, loads

            if value.startswith("["):
                try:
                    return loads(value)
                except JSONDecodeError:
                    logger.warning(
                        dumps(
                            ConfigurationError(
                                f"Value could not be parsed {key}: [{value}]. Using default."
                            ).to_payload(),
                            indent=2,
                        )
                    )
                    return object()
            return value

        values = {
            name: _parse_args(key=name, value=environ.get(name.upper(), ""))
            for name in cls.model_fields
        }
        try:
            return cls.model_validate(values)
        except ValidationError as exc:
            problems = {
                ".".join(str(part) for part in error["loc"]) or "settings": error["msg"]
                for error in exc.errors()
            }
            raise ConfigurationError("Invalid configuration", details=problems) from exc
