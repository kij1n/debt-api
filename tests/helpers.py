from pydantic import BaseModel

from debt_api.services.models.debt import DebtCreate, DebtRead, DebtUpdate
from debt_api.services.models.debtor import DebtorCreate, DebtorRead, DebtorUpdate


def extract_one[T: BaseModel](response, model: type[T]) -> T:
    data = response.json()["data"]
    if isinstance(data, list):
        raise TypeError("Response should contain only one object.")

    return model.model_validate(data, extra="ignore")


def extract_many[T: BaseModel](response, model: type[T]) -> list[T]:
    data = response.json()["data"]
    if not isinstance(data, list):
        raise TypeError("Response should contain more than one object.")

    return [
        model.model_validate(item, extra="ignore") for item in response.json()["data"]
    ]


def assert_same[T: BaseModel](response, orig: T, model: type[T]) -> None:
    if model in [DebtRead, DebtCreate, DebtUpdate]:
        exclude = {"id", "date_added", "date_settled"}
    else:
        exclude = {"id", "date_added"}

    data = extract_one(response, model)
    assert data.model_dump(exclude=exclude, by_alias=True) == orig.model_dump(
        exclude=exclude, by_alias=True
    )


def assert_same_debt(
    debt: DebtRead | DebtCreate | DebtUpdate, orig: DebtRead | DebtCreate | DebtUpdate
):
    exclude = {"id", "date_added", "date_settled"}
    assert debt.model_dump(exclude=exclude, by_alias=True) == orig.model_dump(
        exclude=exclude, by_alias=True
    )


def assert_same_debtor(
    debtor: DebtorRead | DebtorCreate | DebtorUpdate,
    orig: DebtorRead | DebtorCreate | DebtorUpdate,
):
    exclude = {"id", "date_added"}
    assert debtor.model_dump(exclude=exclude, by_alias=True) == orig.model_dump(
        exclude=exclude, by_alias=True
    )
