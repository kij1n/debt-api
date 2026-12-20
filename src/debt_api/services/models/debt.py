from datetime import date
from decimal import Decimal

from pydantic import Field

from debt_api.db.models import DebtDireciton
from debt_api.services.models.base_config import BaseConfig


class DebtModel(BaseConfig):
    id: int | None = None
    # batch_id: int | None = None
    debtor_id: int
    amount: Decimal = Field(ge=0)
    description: str = Field(max_length=300)
    direction: DebtDireciton
    date_added: date | None = None
    date_settled: date | None = None


class IncompleteDebtModel(BaseConfig):
    id: int | None = None
    batch_id: int | None = None
    debtor_name: int
    amount: Decimal | None = Field(None, ge=0)
    description: str | None = Field(default=None, max_length=300)
    direction: DebtDireciton | None = None
    date_added: date | None = None
    date_settled: date | None = None
