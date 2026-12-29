from datetime import date
from decimal import Decimal

from pydantic import Field

from debt_api.db.models import PaymentDirection
from debt_api.services.models.base_config import BaseConfig


class PaymentRead(BaseConfig):
    id: int = Field(gt=0)
    debtor_id: int = Field(gt=0)
    amount: Decimal = Field(gt=0)
    direction: PaymentDirection
    description: str = Field(max_length=300)
    date_added: date


class PaymentCreate(BaseConfig):
    debtor_id: int
    amount: Decimal = Field(gt=0)
    direction: PaymentDirection
    description: str = Field(max_length=300)
    date_added: date | None = None


class PaymentUpdate(BaseConfig):
    description: str | None = Field(default=None, max_length=300)
    date_added: date | None = None
