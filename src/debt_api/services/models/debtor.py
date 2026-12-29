from datetime import date

from pydantic import Field

from debt_api.services.models.base_config import BaseConfig


class DebtorRead(BaseConfig):
    id: int
    name: str = Field(max_length=300)
    date_added: date


class DebtorCreate(BaseConfig):
    name: str = Field(max_length=300)
    date_added: date | None = None


class DebtorUpdate(BaseConfig):
    id: int | None = None
    name: str | None = Field(default=None, max_length=300)
    date_added: date | None = None
