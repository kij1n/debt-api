from decimal import Decimal

from pydantic import Field

from debt_api.services.models.base_config import BaseConfig


class AllocationModel(BaseConfig):
    payment_id: int
    debt_id: int
    amount: Decimal = Field(gt=0)


class IncompleteAllocationModel(BaseConfig):
    payment_id: int | None = None
    debt_id: int | None = None
    amount: Decimal | None = Field(None, gt=0)
