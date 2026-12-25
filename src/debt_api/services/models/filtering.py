from datetime import date
from decimal import Decimal
from enum import StrEnum

from pydantic import Field, computed_field

from debt_api.services.models.base_config import BaseConfig


class SortBy(StrEnum):
    NAME = "name"
    DESCRIPTION = "description"
    DATE_ADDED = "dateAdded"
    DATE_SETTLED = "dateSettled"
    AMOUNT = "amount"


class SortDirection(StrEnum):
    ASC = "ascending"
    DESC = "descending"

    @classmethod
    def _missing_(cls, value):
        if not isinstance(value, str):
            return None

        if value in ["asc"]:
            return cls.__members__.get("ASC")

        if value in ["desc"]:
            return cls.__members__.get("DESC")


class Sorting(BaseConfig):
    sort_by: SortBy = SortBy.DATE_ADDED
    sort_direction: SortDirection = SortDirection.ASC


class Pagination(BaseConfig):
    limit: int = Field(50, ge=1, le=200)
    page: int = Field(1, ge=0, alias="p")

    @computed_field(return_type=int)
    @property
    def offset(self):
        return max(self.limit * (self.page - 1), 0)


class DateRange(BaseConfig):
    date_from: date | None = None
    date_to: date | None = None


class AmountRange(BaseConfig):
    amount_min: Decimal | None = Field(None, ge=0)
    amount_max: Decimal | None = Field(None, ge=0)


class PaymentFilter(Pagination, DateRange, AmountRange, Sorting):
    debtor_id: int | None = None


class DebtFilter(Pagination, DateRange, AmountRange, Sorting):
    id: int | None = None
    debtor_id: int | None = None


class DebtorFilter(Pagination, DateRange, Sorting):
    id: int | None = None
    name: str | None = None
