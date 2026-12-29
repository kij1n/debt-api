from decimal import Decimal

from pydantic import Field

from debt_api.services.models.base_config import BaseConfig


class AllocationRead(BaseConfig):
    payment_id: int
    debt_id: int
    amount: Decimal = Field(gt=0)
