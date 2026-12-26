from pydantic import BaseModel, ConfigDict


class ResponseTemplate[T](BaseModel):
    model_config = ConfigDict(extra="forbid")

    data: T | None = None
    error: str | dict[str, str] = ""
