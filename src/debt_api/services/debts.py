from fastapi import status
from sqlalchemy.orm import Session

from debt_api.db.debtors import db_query_debtor
from debt_api.db.debts import db_add_debt, db_query_debt, db_remove_debt, db_update_debt
from debt_api.exceptions import InvalidFilter, ItemDoesNotExist
from debt_api.labels import ResponseLabel
from debt_api.services.models import DebtFilter, DebtModel, IncompleteDebtModel
from debt_api.services.models.filtering import DebtorFilter


def get_debt(filter: DebtFilter, session: Session) -> DebtModel | list[DebtModel]:
    debt = db_query_debt(filter, session)

    if debt is None:
        raise ItemDoesNotExist(ResponseLabel.no_item_with_this_id)

    return debt


def add_debt(model: DebtModel, session: Session) -> None | DebtModel:
    if db_query_debtor(DebtorFilter(id=model.debtor_id), session) is None:
        raise ItemDoesNotExist(msg=ResponseLabel.debtor_does_not_exist)

    return db_add_debt(model, session)


def update_debt(model: IncompleteDebtModel, session: Session) -> DebtModel:
    db_query_debt(DebtFilter(id=model.id), session)

    return db_update_debt(model, session)


def delete_debt(filter: DebtFilter, session: Session) -> None:
    try:
        db_query_debt(DebtFilter(id=filter.id), session)
    except ItemDoesNotExist:
        raise InvalidFilter(
            ResponseLabel.no_item_with_this_id, status.HTTP_409_CONFLICT
        )

    return db_remove_debt(filter, session)
