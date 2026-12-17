from fastapi import status
from sqlalchemy.orm import Session

from debt_api.db.debtors import db_add_debtor, db_query_debtor, db_update_debtor
from debt_api.exceptions import InvalidFilter, ItemAlreadyExists
from debt_api.labels import ResponseLabel
from debt_api.services.models import DebtorFilter, DebtorModel, IncompleteDebtorModel


def get_debtor(
    filter: DebtorFilter, session: Session
) -> None | DebtorModel | list[DebtorModel]:
    return db_query_debtor(filter, session)


def add_debtor(model: DebtorModel, session: Session) -> DebtorModel | None:
    if get_debtor(filter=DebtorFilter(name=model.name), session=session):
        raise ItemAlreadyExists(
            msg=ResponseLabel.debtor_already_exists, code=status.HTTP_409_CONFLICT
        )
    return db_add_debtor(model, session)


def update_debtor(model: IncompleteDebtorModel, session: Session) -> DebtorModel | None:
    if model.id is None or db_query_debtor(DebtorFilter(id=model.id), session) is None:
        raise InvalidFilter(msg=ResponseLabel.no_id, code=status.HTTP_404_NOT_FOUND)
    return db_update_debtor(model, session)
