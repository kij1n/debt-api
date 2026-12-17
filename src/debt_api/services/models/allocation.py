from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class AllocationModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    payment_id: int
    debt_id: int
    amount: Decimal = Field(gt=0)


class IncompleteAllocationModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    payment_id: int | None = None
    debt_id: int | None = None
    amount: Decimal | None = Field(None, gt=0)
