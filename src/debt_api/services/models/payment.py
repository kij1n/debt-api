from datetime import date
from decimal import Decimal

from pydantic import Field

from debt_api.services.models.base_config import BaseConfig


class PaymentModel(BaseConfig):
    id: int
    debtor_id: int
    amount: Decimal = Field(ge=0)
    description: str
    date_added: date


class IncompletePaymentModel(BaseConfig):
    id: int | None = None
    debtor_id: int | None = None
    amount: Decimal | None = Field(None, ge=0)
    description: str | None = None
    date_added: date | None = None
