from typing import Any

from pydantic import BaseModel, ConfigDict


class ResponseTemplate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    data: list[Any] | Any | None = []
    errors: list[Exception] = []
