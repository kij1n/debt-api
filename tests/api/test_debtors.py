import faker


def test_get_nonexistent_debtor(client, cleanup):
    response = client.get("/api/debtor/?name=test1")
    assert response.json() is None
    assert response.status_code == 200
    response = client.get("/api/debtor/?name=test2&id=5")
    assert response.json() is None
    assert response.status_code == 200
    response = client.get("/api/debtor/?name=test")
    assert response.json() is None
    assert response.status_code == 200


def _get_random_debtor(seed) -> dict[str, str]:
    f = faker.Faker()
    f.seed_instance = seed
    return {"name": f.name()}


def test_add_debtor(client, cleanup):
    fake_debtor = _get_random_debtor(1)
    response = client.post("/api/debtor/", json=fake_debtor)
    assert response.status_code == 200
    assert response.json() is None
    get_response = client.get(f"/api/debtor/?name={fake_debtor['name']}")
    assert get_response.json()["name"] == fake_debtor["name"]


def test_add_existing_debtor(client, cleanup):
    fake_debtor = _get_random_debtor(1)
    response = client.post("/api/debtor/", json=fake_debtor)
    assert response.status_code == 200
    assert response.json() is None

    response = client.post("/api/debtor/", json=fake_debtor)
    assert response.status_code == 200
    assert response.json() == "Debtor aleady exists."


def test_get_existing_debtor_by_id(client, cleanup):
    fake_debtor = _get_random_debtor(1)
    response = client.post("/api/debtor/", json=fake_debtor)
    assert response.status_code == 200
    assert response.json() is None
    get_response = client.get(f"/api/debtor/?name={fake_debtor['name']}")
    assert response.status_code == 200
    id = get_response.json()["id"]
    get_response = client.get(f"/api/debtor/?id={id}")
    assert get_response.status_code == 200
    assert get_response.json()["name"] == fake_debtor["name"]


def test_get_existsing_debtor_by_filter(client, cleanup):
    pass


def test_get_existing_debtor_limit_and_pagination(client, cleanup):
    pass


def test_update_debtor_info(client, cleanup):
    pass
