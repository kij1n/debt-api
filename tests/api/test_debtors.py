import datetime

import faker
import pytest
from fastapi import status

from debt_api.api.template import ResponseTemplate
from debt_api.labels import ResponseLabel
from debt_api.services.models.debtor import DebtorModel
from tests.helpers import assert_same, extract_one


def test_get_nonexistent_debtor(client, cleanup):
    response = client.get("/api/debtor/?name=test1")
    assert response.json() == ResponseTemplate().model_dump()
    assert response.status_code == status.HTTP_200_OK

    response = client.get("/api/debtor/?name=test2&id=5")
    assert response.json() == ResponseTemplate().model_dump()
    assert response.status_code == status.HTTP_200_OK

    response = client.get("/api/debtor/?name=test")
    assert response.json() == ResponseTemplate().model_dump()
    assert response.status_code == status.HTTP_200_OK


def _get_random_debtor(seed) -> DebtorModel:
    f = faker.Faker(["pl_PL"])
    f.seed_instance = seed
    return DebtorModel(name=f.name())


def test_add_debtor(client, cleanup):
    fake_debtor = _get_random_debtor(seed=1)
    response = client.post("/api/debtor/", json=fake_debtor.model_dump(mode="json"))
    assert response.status_code == status.HTTP_201_CREATED

    data = extract_one(response, DebtorModel)

    assert data.name == fake_debtor.name
    assert isinstance(data.id, int)

    added = datetime.datetime.fromisoformat(str(data.date_added)).date()
    assert added == datetime.datetime.now(tz=datetime.UTC).date()


def test_add_existing_debtor(client, cleanup):
    fake_debtor = _get_random_debtor(seed=1)

    # first add a debtor
    response = client.post("/api/debtor/", json=fake_debtor.model_dump(mode="json"))
    assert response.status_code == status.HTTP_201_CREATED

    response = client.post("/api/debtor/", json=fake_debtor.model_dump(mode="json"))
    assert response.status_code == status.HTTP_409_CONFLICT
    assert (
        response.json()
        == ResponseTemplate(error=ResponseLabel.debtor_already_exists).model_dump()
    )


def test_get_existing_debtor_by_id(client, cleanup):
    fake_debtor = _get_random_debtor(seed=1)

    # add a debotr
    response = client.post("/api/debtor/", json=fake_debtor.model_dump(mode="json"))
    assert response.status_code == status.HTTP_201_CREATED

    id = extract_one(response, DebtorModel).id
    get_response = client.get(f"/api/debtor/{id}")
    assert get_response.status_code == status.HTTP_200_OK

    assert_same(get_response, fake_debtor, DebtorModel)


def test_get_existsing_debtor_by_filter(client, cleanup):
    fake_debtor = _get_random_debtor(seed=1)

    # add a debtor
    response = client.post("/api/debtor/", json=fake_debtor.model_dump(mode="json"))
    assert response.status_code == status.HTTP_201_CREATED

    # test id
    id = extract_one(response, DebtorModel).id
    get_response = client.get(f"/api/debtor/?id={id}")
    assert_same(get_response, fake_debtor, DebtorModel)

    # test name
    name = fake_debtor.name
    get_response = client.get(f"/api/debtor/?name={name}")
    assert_same(get_response, fake_debtor, DebtorModel)

    # test date range
    today = datetime.datetime.now(tz=datetime.UTC).date()
    get_response = client.get(f"/api/debtor/?date_from={today}")
    assert_same(get_response, fake_debtor, DebtorModel)

    get_response = client.get(f"/api/debtor/?date_to={today}")
    assert_same(get_response, fake_debtor, DebtorModel)
    get_response = client.get(f"/api/debtor/?date_from={today}&date_to={today}")
    assert_same(get_response, fake_debtor, DebtorModel)

    # test all
    get_response = client.get(
        f"/api/debtor/?date_from={today}&date_to={today}&name={name}"
    )
    assert_same(get_response, fake_debtor, DebtorModel)

    get_response = client.get(f"/api/debtor/?date_from={today}&date_to={today}&id={id}")
    assert_same(get_response, fake_debtor, DebtorModel)

    get_response = client.get(
        f"/api/debtor/?date_from={today}&date_to={today}&id={id}&name={name}"
    )
    assert_same(get_response, fake_debtor, DebtorModel)


def _post_debtor(client, count: int = 1):
    for i in range(count):
        fake_debtor = _get_random_debtor(seed=i)
        response = client.post("/api/debtor/", json=fake_debtor.model_dump(mode="json"))
        if (
            response.status_code == status.HTTP_409_CONFLICT
            and response.json()["error"] == ResponseLabel.debtor_already_exists
        ):
            continue
        assert response.status_code == status.HTTP_201_CREATED


@pytest.mark.slow
def test_get_existing_debtor_limit_and_pagination(client, cleanup):
    count = 400
    _post_debtor(client, count=count)

    # get all debtors
    response = client.get("/api/debtor/")
    qty = len(response.json()["data"])
    assert qty == 50  # 50 is the default

    # test correect limits
    for i in [10, 20, 30, 50, 100, 150, 200]:
        response = client.get(f"/api/debtor/?limit={i}")
        assert response.status_code == status.HTTP_200_OK

        qty = len(response.json()["data"])
        assert qty == i

    # test incorrect limits
    for i in [-1, 0, 1000]:
        response = client.get(f"/api/debtor/?limit={i}")
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT


def test_update_debtor_info(client, cleanup):
    fake_debtor = _get_random_debtor(seed=1)

    # add a debotr
    response = client.post("/api/debtor/", json=fake_debtor.model_dump(mode="json"))
    assert response.status_code == status.HTTP_201_CREATED

    id = extract_one(response, DebtorModel).id

    new_debtor = _get_random_debtor(seed=2)
    response = client.patch(
        f"/api/debtor/{id}", json=new_debtor.model_dump(mode="json")
    )
    assert response.status_code == status.HTTP_200_OK

    get_response = client.get(f"/api/debtor/{id}")
    assert_same(get_response, new_debtor, DebtorModel)


def test_update_nonexisting_debtor_info(client, cleanup):
    fake_debtor = _get_random_debtor(seed=1)
    response = client.patch("/api/debtor/1", json=fake_debtor.model_dump(mode="json"))
    assert response.status_code == status.HTTP_404_NOT_FOUND
