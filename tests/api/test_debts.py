# TODO
# GET: filter, id
# POST
# PATCH
# DELETE

import datetime
import random
from decimal import Decimal

import faker
import pytest
from fastapi import status

from debt_api.api.template import ResponseTemplate
from debt_api.db.models import DebtDireciton
from debt_api.labels import ResponseLabel
from debt_api.services.models.debt import DebtModel
from debt_api.services.models.debtor import DebtorModel
from tests.helpers import assert_same_debt, extract_debt_data, extract_debtor_data


def test_get_nonexistent_debt(client, cleanup):
    response = client.get("/api/debts/?id=1")
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == ResponseTemplate(data=[]).model_dump()

    response = client.get("/api/debts/?id=2&debtor_id=2")
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == ResponseTemplate(data=[]).model_dump()

    response = client.get("/api/debts/?id=1&amount_min=100")
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == ResponseTemplate(data=[]).model_dump()


def _fake_debt(seed: int, debtor_id: int) -> DebtModel:
    faker.Faker.seed(seed)
    f = faker.Faker(["pl_PL"])
    return DebtModel(
        debtor_id=debtor_id,
        amount=random.randint(1, 1000),
        description=f.sentence(nb_words=random.randint(1, 10)),
        direction=random.choice([DebtDireciton.LENT, DebtDireciton.BORROWED]),
    )


def _fake_debtor(seed: int) -> DebtorModel:
    faker.Faker.seed(seed)
    f = faker.Faker(["pl_PL"])
    return DebtorModel(name=f.name())


def test_add_debt_with_nonexistend_debtor(client, cleanup):
    fake_debt = _fake_debt(seed=1, debtor_id=1).model_dump(mode="json")
    response = client.post("/api/debts/", json=fake_debt)
    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert (
        response.json()
        == ResponseTemplate(error=ResponseLabel.debtor_does_not_exist).model_dump()
    )


def _create_debtor(client) -> int:
    fake_debtor = _fake_debtor(seed=1).model_dump(mode="json")
    response = client.post("/api/debtor/", json=fake_debtor)
    assert response.status_code == status.HTTP_201_CREATED

    data = extract_debtor_data(response)

    if data.id is None:
        raise ValueError("ID nie może być 'None'")

    return data.id


def test_add_debt(client, cleanup):
    id = _create_debtor(client)
    fake_debt = _fake_debt(seed=1, debtor_id=id)
    response = client.post("/api/debts/", json=fake_debt.model_dump(mode="json"))
    assert response.status_code == status.HTTP_201_CREATED

    assert_same_debt(response, fake_debt)

    data = extract_debt_data(response)
    added = datetime.datetime.fromisoformat(str(data.date_added)).date()
    assert added == datetime.datetime.now(tz=datetime.UTC).date()


def test_get_debt_by_id(client, cleanup):
    debtor_id = _create_debtor(client)
    fake_debt = _fake_debt(seed=1, debtor_id=debtor_id)
    response = client.post("/api/debts/", json=fake_debt.model_dump(mode="json"))
    assert response.status_code == status.HTTP_201_CREATED

    id = extract_debt_data(response).id

    response = client.get(f"/api/debts/{id}")
    assert response.status_code == status.HTTP_200_OK
    assert_same_debt(response, fake_debt)


def test_get_debt_by_filter(client, cleanup):
    debtor_id = _create_debtor(client)
    amount = 50
    fake_debt = _fake_debt(seed=1, debtor_id=debtor_id)
    fake_debt.amount = Decimal(amount)
    response = client.post("/api/debts/", json=fake_debt.model_dump(mode="json"))
    assert response.status_code == status.HTTP_201_CREATED

    # Debtor id
    response = client.get(f"/api/debts/?debtor_id={debtor_id}")
    assert response.status_code == status.HTTP_200_OK
    assert_same_debt(response, fake_debt)

    # Date range
    today = datetime.datetime.now(tz=datetime.UTC).date()

    response = client.get(f"/api/debts/?date_to={today}")
    assert response.status_code == status.HTTP_200_OK
    assert_same_debt(response, fake_debt)

    response = client.get(f"/api/debts/?date_from={today}")
    assert response.status_code == status.HTTP_200_OK
    assert_same_debt(response, fake_debt)

    response = client.get(f"/api/debts/?date_to={today}&date_from={today}")
    assert response.status_code == status.HTTP_200_OK
    assert_same_debt(response, fake_debt)

    # Amount
    response = client.get(f"/api/debts/?amount_min={amount}")
    assert response.status_code == status.HTTP_200_OK
    assert_same_debt(response, fake_debt)

    response = client.get(f"/api/debts/?amount_max={amount}")
    assert response.status_code == status.HTTP_200_OK
    assert_same_debt(response, fake_debt)

    response = client.get(f"/api/debts/?amount_min={amount}&amount_max={amount}")
    assert response.status_code == status.HTTP_200_OK
    assert_same_debt(response, fake_debt)


def _post_debt(client, count: int, debtor_id: int) -> None:
    for i in range(count):
        fake_debt = _fake_debt(i, debtor_id)
        response = client.post("/api/debts/", json=fake_debt.model_dump(mode="json"))
        print(response.json())
        assert response.status_code == status.HTTP_201_CREATED


@pytest.mark.slow
def test_get_existing_debt_limit_and_pagination(client, cleanup):
    debtor_id = _create_debtor(client)
    count = 400
    _post_debt(client, count, debtor_id)

    # get all debts
    response = client.get("/api/debts/")
    qty = len(response.json()["data"])
    assert qty == 50  # 50 is the default

    # test correect limits
    for i in [10, 20, 30, 50, 100, 150, 200]:
        response = client.get(f"/api/debts/?debtor_id={debtor_id}&limit={i}")
        assert response.status_code == status.HTTP_200_OK

        qty = len(response.json()["data"])
        assert qty == i

    # test incorrect limits
    for i in [-1, 0, 1000]:
        response = client.get(f"/api/debts/?debtor_id={debtor_id}&limit={i}")
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
