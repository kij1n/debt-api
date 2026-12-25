from pydantic import BaseModel

from debt_api.services.models.debt import DebtModel
from debt_api.services.models.debtor import DebtorModel


def extract_one[T: BaseModel](response, model: type[T]) -> T:
    data = response.json()["data"]
    if isinstance(data, list):
        raise TypeError("Response should contain only one object.")

    return model.model_validate(data)


def extract_many[T: BaseModel](response, model: type[T]) -> list[T]:
    data = response.json()["data"]
    if not isinstance(data, list):
        raise TypeError("Response should contain more than one object.")

    return [model.model_validate(item) for item in response.json()["data"]]


def assert_same[T: BaseModel](response, orig: T, model: type[T]) -> None:
    if T == DebtModel:
        exclude = {"id", "date_added", "date_settled"}
    else:
        exclude = {"id", "date_added"}

    data = extract_one(response, type(orig))
    assert data.model_dump(exclude=exclude) == orig.model_dump(exclude=exclude)


def assert_same_debt(debt: DebtModel, orig: DebtModel):
    exclude = {"id", "date_added", "date_settled"}
    assert debt.model_dump(exclude=exclude) == orig.model_dump(exclude=exclude)


def assert_same_debtor(debtor: DebtorModel, orig: DebtorModel):
    exclude = {"id", "date_added"}
    assert debtor.model_dump(exclude=exclude) == orig.model_dump(exclude=exclude)
