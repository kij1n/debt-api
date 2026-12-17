import os

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import URL, create_engine
from sqlalchemy.orm import Session

from debt_api.api import app
from debt_api.db import get_session
from debt_api.db.models import Base


def _get_engine():
    db_pass = os.getenv("TEST_DB_PASSWORD")
    db_port = int(os.getenv("TEST_DB_PORT", "5432"))
    db_user = os.getenv("TEST_DB_USER", "postgres")
    db_name = os.getenv("TEST_DB", "postgres")
    db_server = os.getenv("TEST_DB_SERVER", "localhost")

    if None in [db_pass, db_port, db_user, db_name, db_server]:
        raise ValueError("Data for the test database required.")

    url = URL.create(
        "postgresql+psycopg",
        password=db_pass,
        port=db_port,
        username=db_user,
        database=db_name,
        host=db_server,
    )

    return create_engine(url)


def get_test_session():
    engine = _get_engine()
    Base.metadata.create_all(engine)

    with Session(engine) as session:
        yield session


def db_cleanup():
    Base.metadata.drop_all(_get_engine())


@pytest.fixture
def cleanup():
    yield
    db_cleanup()


@pytest.fixture(scope="function")
def client():
    app.dependency_overrides[get_session] = get_test_session
    try:
        with TestClient(app) as c:
            yield c
    finally:
        app.dependency_overrides.pop(get_session, None)
