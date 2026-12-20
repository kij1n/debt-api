from datetime import date

from debt_api.services.models.base_config import BaseConfig


class DebtorModel(BaseConfig):
    id: int | None = None
    name: str
    date_added: date | None = None


class IncompleteDebtorModel(BaseConfig):
    id: int | None = None
    name: str | None = None
    date_added: date | None = None
