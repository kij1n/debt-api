import datetime
import random
from decimal import Decimal
from typing import Literal

import faker
import pytest
from fastapi import status
from fastapi.testclient import TestClient
from httpx2 import Response

from debt_api.api.template import ResponseTemplate
from debt_api.db.models import DebtDirection
from debt_api.labels import ResponseLabel
from debt_api.services.models.debt import DebtCreate, DebtRead, DebtUpdate
from debt_api.services.models.debtor import DebtorCreate, DebtorRead
from tests.helpers import assert_same, assert_same_debt, extract_many, extract_one

API_URL = "/api/debts/"


def _response(
    client: TestClient,
    method: Literal["get", "post", "patch", "delete"],
    expected_status=status.HTTP_200_OK,
    path: str = "",
    *,
    json: dict | None = None,
    **params,
) -> Response:
    response = client.request(method, f"{API_URL}{path}", params=params, json=json)
    assert response.status_code == expected_status
    return response


def test_get_nonexistent_debt(client, cleanup):
    response = _response(client, "get", status.HTTP_404_NOT_FOUND, id=1)
    assert (
        response.json()
        == ResponseTemplate(error=ResponseLabel.no_item_with_this_id).model_dump()
    )

    response = _response(client, "get", status.HTTP_404_NOT_FOUND, id=2, debtor_id=2)
    assert (
        response.json()
        == ResponseTemplate(error=ResponseLabel.no_item_with_this_id).model_dump()
    )

    response = _response(client, "get", status.HTTP_404_NOT_FOUND, id=1, amount_min=100)
    assert (
        response.json()
        == ResponseTemplate(error=ResponseLabel.no_item_with_this_id).model_dump()
    )


def _fake_debt(seed: int, debtor_id: int) -> DebtCreate:
    faker.Faker.seed(seed)
    f = faker.Faker(["pl_PL"])
    return DebtCreate(
        debtor_id=debtor_id,
        amount=random.randint(1, 1000),
        description=f.sentence(nb_words=random.randint(1, 10)),
        direction=random.choice([DebtDirection.LENT, DebtDirection.BORROWED]),
    )


def _fake_debtor(seed: int) -> DebtorCreate:
    faker.Faker.seed(seed)
    f = faker.Faker(["pl_PL"])
    return DebtorCreate(name=f.name())


def test_add_debt_with_nonexistend_debtor(client, cleanup):
    fake_debt = _fake_debt(seed=1, debtor_id=1).model_dump(mode="json")
    response = _response(client, "post", status.HTTP_404_NOT_FOUND, json=fake_debt)
    assert (
        response.json()
        == ResponseTemplate(error=ResponseLabel.debtor_does_not_exist).model_dump()
    )


def _create_debtor(client) -> int:
    fake_debtor = _fake_debtor(seed=1).model_dump(mode="json")
    response = client.post("/api/debtor/", json=fake_debtor)
    assert response.status_code == status.HTTP_201_CREATED

    data = extract_one(response, DebtorRead)

    if data.id is None:
        raise ValueError("ID nie może być 'None'")

    return data.id


def test_add_debt(client, cleanup):
    id = _create_debtor(client)
    fake_debt = _fake_debt(seed=1, debtor_id=id)
    response = _response(
        client, "post", status.HTTP_201_CREATED, json=fake_debt.model_dump(mode="json")
    )

    assert_same(response, fake_debt, DebtCreate)

    data = extract_one(response, DebtRead)
    added = datetime.datetime.fromisoformat(str(data.date_added)).date()
    assert added == datetime.datetime.now(tz=datetime.UTC).date()


def test_get_debt_by_id(client, cleanup):
    debtor_id = _create_debtor(client)
    fake_debt = _fake_debt(seed=1, debtor_id=debtor_id)
    response = _response(
        client, "post", status.HTTP_201_CREATED, json=fake_debt.model_dump(mode="json")
    )

    id = extract_one(response, DebtRead).id

    response = _response(client, "get", path=str(id))
    assert not isinstance(response.json()["data"], list)
    assert_same(response, fake_debt, DebtRead)


def test_get_debt_by_filter(client, cleanup):
    debtor_id = _create_debtor(client)
    amount = 50
    fake_debt = _fake_debt(seed=1, debtor_id=debtor_id)
    fake_debt.amount = Decimal(amount)
    _response(
        client, "post", status.HTTP_201_CREATED, json=fake_debt.model_dump(mode="json")
    )

    # Debtor id
    response = _response(client, "get", debtor_id=debtor_id)
    assert_same(response, fake_debt, DebtRead)

    # Date range
    today = datetime.datetime.now(tz=datetime.UTC).date()

    response = _response(client, "get", date_to=today)
    assert_same(response, fake_debt, DebtRead)

    response = _response(client, "get", date_from=today)
    assert_same(response, fake_debt, DebtRead)

    response = _response(client, "get", date_to=today, date_from=today)
    assert_same(response, fake_debt, DebtRead)

    # Amount
    response = _response(client, "get", amount_min=amount)
    assert_same(response, fake_debt, DebtRead)

    response = _response(client, "get", amount_max=amount)
    assert_same(response, fake_debt, DebtRead)

    response = _response(client, "get", amount_min=amount, amount_max=amount)
    assert_same(response, fake_debt, DebtRead)


def _post_debt(client, count: int, debtor_id: int) -> None:
    for i in range(count):
        fake_debt = _fake_debt(i, debtor_id)
        _response(
            client,
            "post",
            status.HTTP_201_CREATED,
            json=fake_debt.model_dump(mode="json"),
        )


def test_debt_update(client, cleanup):
    debtor_id = _create_debtor(client)

    fake = _fake_debt(1, debtor_id)
    fake.amount = Decimal(100)

    response = _response(
        client, "post", status.HTTP_201_CREATED, json=fake.model_dump(mode="json")
    )
    orig = extract_one(response, DebtRead)

    update = DebtUpdate(amount=Decimal(200))
    response = _response(
        client, "patch", path=str(orig.id), json=update.model_dump(mode="json")
    )
    updated = extract_one(response, DebtRead)
    assert updated == orig.model_copy(update={"amount": Decimal(200)})


@pytest.mark.slow
def test_limit(client, cleanup):
    debtor_id = _create_debtor(client)
    count = 400
    _post_debt(client, count, debtor_id)

    # get all debts
    response = _response(client, "get")
    qty = len(response.json()["data"])
    assert qty == 50  # 50 is the default

    # test correect limits
    for i in [10, 20, 30, 50, 100, 150, 200]:
        response = _response(client, "get", debtor_id=debtor_id, limit=i)

        qty = len(response.json()["data"])
        assert qty == i

    # test incorrect limits
    for i in [-1, 0, 1000]:
        _response(
            client,
            "get",
            status.HTTP_422_UNPROCESSABLE_CONTENT,
            debtor_id=debtor_id,
            limit=i,
        )


@pytest.mark.slow
def test_pagination(client, cleanup):
    debtor_id = _create_debtor(client)
    count = 400

    debt_descriptions = [f"Debt {i:03d}" for i in range(count)]

    for name in debt_descriptions:
        _response(
            client,
            "post",
            status.HTTP_201_CREATED,
            json=DebtCreate(
                description=name,
                debtor_id=debtor_id,
                amount=Decimal(50),
                direction=DebtDirection.LENT,
            ).model_dump(mode="json"),
        )

    limit = 20

    # test 1-20 (page 1)
    response = _response(client, "get", limit=limit, p=1, sortBy="description")

    debts = extract_many(response, DebtRead)
    for orig_desc, debt in zip(debt_descriptions[0:20], debts, strict=True):
        assert orig_desc == debt.description

    # test 21-40 (page 2)
    response = _response(client, "get", limit=limit, p=2, sortBy="description")

    debts = extract_many(response, DebtRead)
    for orig_desc, debt in zip(debt_descriptions[20:40], debts, strict=True):
        assert orig_desc == debt.description

    # test 201-220 (page 11)
    response = _response(client, "get", limit=limit, p=11, sortBy="description")

    debts = extract_many(response, DebtRead)
    for orig_desc, debt in zip(debt_descriptions[200:220], debts, strict=True):
        assert orig_desc == debt.description


def test_delete_debt(client, cleanup):
    debtor_id = _create_debtor(client)
    count = 3
    _post_debt(client, count, debtor_id)

    _response(client, "delete", status.HTTP_204_NO_CONTENT, path="1")

    _response(client, "get", status.HTTP_404_NOT_FOUND, path="1")

    # check debt qty
    response = _response(client, "get", debtorId=debtor_id)

    data = extract_many(response, DebtRead)
    assert len(data) == count - 1


def test_sorting_by_date(client, cleanup):
    debtor_id = _create_debtor(client)
    f = faker.Faker()

    fake_debts = [
        DebtCreate(
            debtor_id=debtor_id,
            amount=Decimal(f.random_int(min=1)),
            description=f.sentence(nb_words=4),
            direction=DebtDirection.LENT,
            date_added=datetime.date(2026, 12, i + 1),
        )
        for i in range(5)
    ]
    random.shuffle(fake_debts)

    for debt in fake_debts:
        _response(
            client, "post", status.HTTP_201_CREATED, json=debt.model_dump(mode="json")
        )

    # get latest
    response = _response(client, "get", debtorId=debtor_id, sortBy="dateAdded")
    debts = extract_many(response, DebtRead)

    for orig, debt in zip(sorted(fake_debts, key=lambda x: x.date_added), debts):
        assert_same_debt(orig, debt)

    # get oldest
    response = _response(
        client, "get", debtorId=debtor_id, sortBy="dateAdded", sortDirection="desc"
    )
    debts = extract_many(response, DebtRead)

    for orig, debt in zip(
        sorted(fake_debts, key=lambda x: x.date_added, reverse=True), debts
    ):
        assert_same_debt(orig, debt)


def test_sorting_by_description(client, cleanup):
    debtor_id = _create_debtor(client)
    f = faker.Faker()

    debts = [
        DebtCreate(
            debtor_id=debtor_id,
            amount=Decimal(f.random_int(min=1)),
            description=f"Debt {i}",
            direction=DebtDirection.LENT,
        )
        for i in range(5)
    ]
    random.shuffle(debts)

    for debt in debts:
        _response(
            client, "post", status.HTTP_201_CREATED, json=debt.model_dump(mode="json")
        )

    response = _response(client, "get", debtorId=debtor_id, sortBy="description")

    response_debts = extract_many(response, DebtRead)
    for orig, debt in zip(
        sorted(debts, key=lambda x: x.description), response_debts, strict=True
    ):
        assert_same_debt(orig, debt)

    response = _response(
        client, "get", debtorId=debtor_id, sortBy="description", sortDirection="desc"
    )

    response_debts = extract_many(response, DebtRead)
    for orig, debt in zip(
        sorted(debts, key=lambda x: x.description, reverse=True),
        response_debts,
        strict=True,
    ):
        assert_same_debt(orig, debt)


def test_sorting_by_amount(client, cleanup):
    debtor_id = _create_debtor(client)

    f = faker.Faker()
    debts = [
        DebtCreate(
            debtor_id=debtor_id,
            amount=Decimal(i + 1),
            description=f.sentence(nb_words=5),
            direction=DebtDirection.LENT,
        )
        for i in range(5)
    ]
    random.shuffle(debts)

    for debt in debts:
        _response(
            client, "post", status.HTTP_201_CREATED, json=debt.model_dump(mode="json")
        )

    response = _response(client, "get", debtorId=debtor_id, sortBy="amount")

    response_debts = extract_many(response, DebtRead)
    for orig, debt in zip(
        sorted(debts, key=lambda x: x.amount), response_debts, strict=True
    ):
        assert_same_debt(orig, debt)

    response = _response(
        client, "get", debtorId=debtor_id, sortBy="amount", sortDirection="desc"
    )

    response_debts = extract_many(response, DebtRead)
    for orig, debt in zip(
        sorted(debts, key=lambda x: x.amount, reverse=True), response_debts, strict=True
    ):
        assert_same_debt(orig, debt)
