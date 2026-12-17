import datetime

import faker
from fastapi import status

from debt_api.api.template import ResponseTemplate
from debt_api.labels import ResponseLabel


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


def _get_random_debtor(seed) -> dict[str, str]:
    f = faker.Faker()
    f.seed_instance = seed
    return {"name": f.name()}


def test_add_debtor(client, cleanup):
    fake_debtor = _get_random_debtor(seed=1)
    response = client.post("/api/debtor/", json=fake_debtor)
    assert response.status_code == status.HTTP_201_CREATED

    data = response.json()["data"]

    assert data.get("name") == fake_debtor["name"]
    assert type(data.get("id")) == int

    added = datetime.datetime.fromisoformat(data.get("date_added")).date()
    assert added == datetime.datetime.now(tz=datetime.UTC).date()


def test_add_existing_debtor(client, cleanup):
    fake_debtor = _get_random_debtor(seed=1)

    # first add a debtor
    response = client.post("/api/debtor/", json=fake_debtor)
    assert response.status_code == status.HTTP_201_CREATED

    response = client.post("/api/debtor/", json=fake_debtor)
    assert response.status_code == status.HTTP_409_CONFLICT
    assert (
        response.json()
        == ResponseTemplate(error=ResponseLabel.debtor_already_exists).model_dump()
    )


def test_get_existing_debtor_by_id(client, cleanup):
    fake_debtor = _get_random_debtor(seed=1)

    # add a debotr
    response = client.post("/api/debtor/", json=fake_debtor)
    assert response.status_code == status.HTTP_201_CREATED

    id = response.json()["data"].get("id")
    get_response = client.get(f"/api/debtor/{id}")
    assert get_response.status_code == status.HTTP_200_OK

    data = get_response.json()["data"]
    assert data.get("name") == fake_debtor["name"]


def _verify_correct_debtor(response, original: dict[str, str]) -> bool:
    json = response.json()
    if type(json["data"]) == list:
        data = json["data"][0]
    else:
        data = json["data"]
    return data.get("name") == original["name"]


def test_get_existsing_debtor_by_filter(client, cleanup):
    fake_debtor = _get_random_debtor(seed=1)

    # add a debtor
    response = client.post("/api/debtor/", json=fake_debtor)
    assert response.status_code == status.HTTP_201_CREATED

    # test id
    id = response.json()["data"].get("id")
    get_response = client.get(f"/api/debtor/?id={id}")
    assert _verify_correct_debtor(get_response, fake_debtor)

    # test name
    name = fake_debtor["name"]
    get_response = client.get(f"/api/debtor/?name={name}")
    assert _verify_correct_debtor(get_response, fake_debtor)

    # test date range
    today = datetime.datetime.now(tz=datetime.UTC).date()
    get_response = client.get(f"/api/debtor/?date_from={today}")
    assert _verify_correct_debtor(get_response, fake_debtor)

    get_response = client.get(f"/api/debtor/?date_to={today}")
    assert _verify_correct_debtor(get_response, fake_debtor)

    get_response = client.get(f"/api/debtor/?date_from={today}&date_to={today}")
    assert _verify_correct_debtor(get_response, fake_debtor)

    # test all
    get_response = client.get(
        f"/api/debtor/?date_from={today}&date_to={today}&name={name}"
    )
    assert _verify_correct_debtor(get_response, fake_debtor)

    get_response = client.get(f"/api/debtor/?date_from={today}&date_to={today}&id={id}")
    assert _verify_correct_debtor(get_response, fake_debtor)

    get_response = client.get(
        f"/api/debtor/?date_from={today}&date_to={today}&id={id}&name={name}"
    )
    assert _verify_correct_debtor(get_response, fake_debtor)


def _post_debtor(client, count: int = 1):
    for i in range(count):
        fake_debtor = _get_random_debtor(seed=i)
        response = client.post("/api/debtor/", json=fake_debtor)
        if (
            response.status_code == status.HTTP_409_CONFLICT
            and response.json()["error"] == ResponseLabel.debtor_already_exists
        ):
            continue
        assert response.status_code == status.HTTP_201_CREATED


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
    response = client.post("/api/debtor/", json=fake_debtor)
    assert response.status_code == status.HTTP_201_CREATED

    id = response.json()["data"].get("id")

    new_debtor = _get_random_debtor(seed=2)
    response = client.patch(f"/api/debtor/{id}", json=new_debtor)
    assert response.status_code == status.HTTP_200_OK

    get_response = client.get(f"/api/debtor/{id}")
    assert _verify_correct_debtor(get_response, new_debtor)


def test_update_nonexisting_debtor_info(client, cleanup):
    fake_debtor = _get_random_debtor(seed=1)
    response = client.patch("/api/debtor/1", json=fake_debtor)
    assert response.status_code == status.HTTP_404_NOT_FOUND
