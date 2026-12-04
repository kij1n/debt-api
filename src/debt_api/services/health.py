from sqlalchemy import text
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session


def is_healthy(session: Session) -> bool:
    try:
        session.scalars(text("SELECT 1"))
    except OperationalError:
        return False

    return True
