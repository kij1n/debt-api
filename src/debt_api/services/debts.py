from fastapi import status
from sqlalchemy.orm import Session

from debt_api.db.debtors import db_query_debtor
from debt_api.db.debts import db_add_debt, db_query_debt, db_remove_debt, db_update_debt
from debt_api.exceptions import InvalidFilter, ItemDoesNotExist
from debt_api.labels import ResponseLabel
from debt_api.services.models import DebtFilter, DebtModel, IncompleteDebtModel
from debt_api.services.models.filtering import DebtorFilter


def get_debt(filter: DebtFilter, session: Session) -> None | list[DebtModel]:
    return db_query_debt(filter, session)


def add_debt(model: DebtModel, session: Session) -> None | DebtModel:
    if db_query_debtor(DebtorFilter(id=model.debtor_id), session) is None:
        raise ItemDoesNotExist(
            msg=ResponseLabel.debtor_does_not_exist, code=status.HTTP_409_CONFLICT
        )

    return db_add_debt(model, session)


def update_debt(model: IncompleteDebtModel, session: Session) -> DebtModel:
    if db_query_debt(DebtFilter(id=model.id), session) is None:
        raise InvalidFilter(
            msg=ResponseLabel.no_item_with_this_id, code=status.HTTP_409_CONFLICT
        )

    return db_update_debt(model, session)


def delete_debt(filter: DebtFilter, session: Session) -> None:
    if db_query_debt(DebtFilter(id=filter.id), session) is None:
        raise InvalidFilter(
            msg=ResponseLabel.no_item_with_this_id, code=status.HTTP_409_CONFLICT
        )

    return db_remove_debt(filter, session)
