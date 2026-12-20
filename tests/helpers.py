from debt_api.services.models.debt import DebtModel
from debt_api.services.models.debtor import DebtorModel


def extract_debtor_data(response) -> DebtorModel:
    json = response.json()
    if type(json["data"]) == list:
        data = json["data"][0]
    else:
        data = json["data"]

    return DebtorModel.model_validate(data)


def extract_debt_data(response) -> DebtModel:
    json = response.json()
    if type(json["data"]) == list:
        data = json["data"][0]
    else:
        data = json["data"]
    return DebtModel.model_validate(data)


def assert_same_debt(response, orig: DebtModel) -> None:
    data = extract_debt_data(response)

    exclude = {"id", "date_added", "date_settled"}
    assert data.model_dump(exclude=exclude) == orig.model_dump(exclude=exclude)


def assert_same_debtor(response, orig: DebtorModel) -> None:
    data = extract_debtor_data(response)

    exclude = {"id", "date_added"}
    assert data.model_dump(exclude=exclude) == orig.model_dump(exclude=exclude)
