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
from tests.helpers import assert_same, assert_same_debt, extract_many, extract_one


def test_get_nonexistent_debt(client, cleanup):
    response = client.get("/api/debts/?id=1")
    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert (
        response.json()
        == ResponseTemplate(error=ResponseLabel.no_item_with_this_id).model_dump()
    )

    response = client.get("/api/debts/?id=2&debtor_id=2")
    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert (
        response.json()
        == ResponseTemplate(error=ResponseLabel.no_item_with_this_id).model_dump()
    )

    response = client.get("/api/debts/?id=1&amount_min=100")
    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert (
        response.json()
        == ResponseTemplate(error=ResponseLabel.no_item_with_this_id).model_dump()
    )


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

    data = extract_one(response, DebtorModel)

    if data.id is None:
        raise ValueError("ID nie może być 'None'")

    return data.id


def test_add_debt(client, cleanup):
    id = _create_debtor(client)
    fake_debt = _fake_debt(seed=1, debtor_id=id)
    response = client.post("/api/debts/", json=fake_debt.model_dump(mode="json"))
    assert response.status_code == status.HTTP_201_CREATED

    assert_same(response, fake_debt, DebtModel)

    data = extract_one(response, DebtModel)
    added = datetime.datetime.fromisoformat(str(data.date_added)).date()
    assert added == datetime.datetime.now(tz=datetime.UTC).date()


def test_get_debt_by_id(client, cleanup):
    debtor_id = _create_debtor(client)
    fake_debt = _fake_debt(seed=1, debtor_id=debtor_id)
    response = client.post("/api/debts/", json=fake_debt.model_dump(mode="json"))
    assert response.status_code == status.HTTP_201_CREATED

    id = extract_one(response, DebtModel).id

    response = client.get(f"/api/debts/{id}")
    assert response.status_code == status.HTTP_200_OK
    assert not isinstance(response.json()["data"], list)
    assert_same(response, fake_debt, DebtModel)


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
    assert_same(response, fake_debt, DebtModel)

    # Date range
    today = datetime.datetime.now(tz=datetime.UTC).date()

    response = client.get(f"/api/debts/?date_to={today}")
    assert response.status_code == status.HTTP_200_OK
    assert_same(response, fake_debt, DebtModel)

    response = client.get(f"/api/debts/?date_from={today}")
    assert response.status_code == status.HTTP_200_OK
    assert_same(response, fake_debt, DebtModel)

    response = client.get(f"/api/debts/?date_to={today}&date_from={today}")
    assert response.status_code == status.HTTP_200_OK
    assert_same(response, fake_debt, DebtModel)

    # Amount
    response = client.get(f"/api/debts/?amount_min={amount}")
    assert response.status_code == status.HTTP_200_OK
    assert_same(response, fake_debt, DebtModel)

    response = client.get(f"/api/debts/?amount_max={amount}")
    assert response.status_code == status.HTTP_200_OK
    assert_same(response, fake_debt, DebtModel)

    response = client.get(f"/api/debts/?amount_min={amount}&amount_max={amount}")
    assert response.status_code == status.HTTP_200_OK
    assert_same(response, fake_debt, DebtModel)


def _post_debt(client, count: int, debtor_id: int) -> None:
    for i in range(count):
        fake_debt = _fake_debt(i, debtor_id)
        response = client.post("/api/debts/", json=fake_debt.model_dump(mode="json"))
        assert response.status_code == status.HTTP_201_CREATED


@pytest.mark.slow
def test_limit(client, cleanup):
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


@pytest.mark.slow
def test_pagination(client, cleanup):
    debtor_id = _create_debtor(client)
    count = 400

    debt_descriptions = [f"Debt {i:03d}" for i in range(count)]

    for name in debt_descriptions:
        response = client.post(
            "/api/debts/",
            json=DebtModel(
                description=name,
                debtor_id=debtor_id,
                amount=Decimal(50),
                direction=DebtDireciton.LENT,
            ).model_dump(mode="json"),
        )
        assert response.status_code == status.HTTP_201_CREATED

    limit = 20

    # test 1-20 (page 1)
    response = client.get(f"/api/debts/?limit={limit}&p=1&sortBy=description")
    assert response.status_code == status.HTTP_200_OK

    debts = extract_many(response, DebtModel)
    for orig_desc, debt in zip(debt_descriptions[0:20], debts, strict=True):
        assert orig_desc == debt.description

    # test 21-40 (page 2)
    response = client.get(f"/api/debts/?limit={limit}&p=2&sortBy=description")
    assert response.status_code == status.HTTP_200_OK

    debts = extract_many(response, DebtModel)
    for orig_desc, debt in zip(debt_descriptions[20:40], debts, strict=True):
        assert orig_desc == debt.description

    # test 201-220 (page 11)
    response = client.get(f"/api/debts/?limit={limit}&p=11&sortBy=description")
    assert response.status_code == status.HTTP_200_OK

    debts = extract_many(response, DebtModel)
    for orig_desc, debt in zip(debt_descriptions[200:220], debts, strict=True):
        assert orig_desc == debt.description


def test_delete_debt(client, cleanup):
    debtor_id = _create_debtor(client)
    count = 3
    _post_debt(client, count, debtor_id)

    response = client.delete("/api/debts/1")
    assert response.status_code == status.HTTP_204_NO_CONTENT

    response = client.get("/api/debts/1")
    assert response.status_code == status.HTTP_404_NOT_FOUND

    # check debt qty
    response = client.get(f"/api/debts/?debtorId={debtor_id}")
    assert response.status_code == status.HTTP_200_OK

    data = extract_many(response, DebtModel)
    assert len(data) == count - 1


def test_sorting_by_date(client, cleanup):
    debtor_id = _create_debtor(client)
    f = faker.Faker()

    fake_debts = [
        DebtModel(
            debtor_id=debtor_id,
            amount=Decimal(f.random_number()),
            description=f.sentence(nb_words=4),
            direction=DebtDireciton.LENT,
            date_added=datetime.date(2026, 12, i + 1),
        )
        for i in range(5)
    ]
    random.shuffle(fake_debts)

    for debt in fake_debts:
        response = client.post("/api/debts/", json=debt.model_dump(mode="json"))
        assert response.status_code == status.HTTP_201_CREATED

    # get latest
    response = client.get(f"/api/debts/?debtorId={debtor_id}&sortBy=dateAdded")
    assert response.status_code == status.HTTP_200_OK
    debts = extract_many(response, DebtModel)

    for orig, debt in zip(sorted(fake_debts, key=lambda x: x.date_added), debts):
        assert_same_debt(orig, debt)

    # get oldest
    response = client.get(
        f"/api/debts/?debtorId={debtor_id}&sortBy=dateAdded&sortDirection=desc"
    )
    assert response.status_code == status.HTTP_200_OK
    debts = extract_many(response, DebtModel)

    for orig, debt in zip(
        sorted(fake_debts, key=lambda x: x.date_added, reverse=True), debts
    ):
        assert_same_debt(orig, debt)


def test_sorting_by_description(client, cleanup):
    debtor_id = _create_debtor(client)
    f = faker.Faker()

    debts = [
        DebtModel(
            debtor_id=debtor_id,
            amount=Decimal(f.random_number()),
            description=f"Debt {i}",
            direction=DebtDireciton.LENT,
        )
        for i in range(5)
    ]
    random.shuffle(debts)

    for debt in debts:
        response = client.post("/api/debts/", json=debt.model_dump(mode="json"))
        assert response.status_code == status.HTTP_201_CREATED

    response = client.get(f"/api/debts/?debtorId={debtor_id}&sortBy=description")
    assert response.status_code == status.HTTP_200_OK

    response_debts = extract_many(response, DebtModel)
    for orig, debt in zip(
        sorted(debts, key=lambda x: x.description), response_debts, strict=True
    ):
        assert_same_debt(orig, debt)

    response = client.get(
        f"/api/debts/?debtorId={debtor_id}&sortBy=description&sortDirection=desc"
    )
    assert response.status_code == status.HTTP_200_OK

    response_debts = extract_many(response, DebtModel)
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
        DebtModel(
            debtor_id=debtor_id,
            amount=Decimal(i),
            description=f.sentence(nb_words=5),
            direction=DebtDireciton.LENT,
        )
        for i in range(5)
    ]
    random.shuffle(debts)

    for debt in debts:
        response = client.post("/api/debts/", json=debt.model_dump(mode="json"))
        assert response.status_code == status.HTTP_201_CREATED

    response = client.get(f"/api/debts/?debtorId={debtor_id}&sortBy=amount")
    assert response.status_code == status.HTTP_200_OK

    response_debts = extract_many(response, DebtModel)
    for orig, debt in zip(
        sorted(debts, key=lambda x: x.amount), response_debts, strict=True
    ):
        assert_same_debt(orig, debt)

    response = client.get(
        f"/api/debts/?debtorId={debtor_id}&sortBy=amount&sortDirection=desc"
    )
    assert response.status_code == status.HTTP_200_OK

    response_debts = extract_many(response, DebtModel)
    for orig, debt in zip(
        sorted(debts, key=lambda x: x.amount, reverse=True), response_debts, strict=True
    ):
        assert_same_debt(orig, debt)
