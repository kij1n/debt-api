from datetime import date
from decimal import Decimal

from pydantic import Field

from debt_api.db.models import DebtDirection
from debt_api.services.models.base_config import BaseConfig


class DebtCreate(BaseConfig):
    debtor_id: int = Field(gt=0)
    amount: Decimal = Field(gt=0)
    description: str = Field(max_length=300)
    direction: DebtDirection
    date_added: date | None = None


class DebtRead(BaseConfig):
    id: int
    # batch_id: int | None = None
    debtor_id: int
    amount: Decimal
    # amount_settled: Decimal
    description: str
    direction: DebtDirection
    date_added: date | None = None
    date_settled: date | None


class DebtUpdate(BaseConfig):
    id: int | None = None  # id is given in the api endpoint
    amount: Decimal | None = Field(default=None, gt=0)
    description: str | None = Field(default=None, max_length=300)
    direction: DebtDirection | None = None
    date_added: date | None = None
