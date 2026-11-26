import os
from typing import Self

from dotenv import load_dotenv
from pydantic import BaseModel, ValidationError

from local_mcp.errors import ConfigurationError


class Settings(BaseModel):
    server_host: str
    server_port: str

    @classmethod
    def from_env(cls) -> Self:
        load_dotenv()
        values = {
            name: os.environ[name.upper()]
            for name in cls.model_fields
            if os.environ.get(name.upper(), "").strip()
        }
        try:
            return cls.model_validate(values)
        except ValidationError as exc:
            problems = {
                ".".join(str(part) for part in error["loc"]) or "settings": error["msg"]
                for error in exc.errors()
            }
            raise ConfigurationError("Invalid configuration", details=problems) from exc
