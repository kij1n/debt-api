from datetime import date

from pydantic import BaseModel, ConfigDict


class DebtorModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int | None = None
    name: str
    date_added: date | None = None


class IncompleteDebtorModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int | None = None
    name: str | None = None
    date_added: date | None = None
