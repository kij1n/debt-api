from datetime import date
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from debt_api.db.models import DebtDireciton


class DebtModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int | None = None
    # batch_id: int | None = None
    debtor_id: int
    amount: Decimal = Field(ge=0)
    description: str
    direction: DebtDireciton
    date_added: date | None = None
    date_settled: date | None = None


class IncompleteDebtModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int | None = None
    batch_id: int | None = None
    debtor_name: int
    amount: Decimal | None = Field(None, ge=0)
    description: str | None = None
    direction: DebtDireciton | None = None
    date_added: date | None = None
    date_settled: date | None = None
