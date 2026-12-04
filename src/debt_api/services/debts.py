from sqlalchemy.orm import Session

from debt_api.db.debts import db_add_debt, db_query_debt, db_remove_debt, db_update_debt
from debt_api.services.models import DebtFilter, DebtModel, IncompleteDebtModel


def get_debt(filter: DebtFilter, session: Session):
    return db_query_debt(filter, session)


def add_debt(model: DebtModel, session: Session):
    return db_add_debt(model, session)


def update_debt(model: IncompleteDebtModel, session: Session):
    if db_query_debt(DebtFilter(id=model.id), session) is None:
        return "No debt with this id."

    return db_update_debt(model, session)


def delete_debt(filter: DebtFilter, session: Session):
    if db_query_debt(DebtFilter(id=filter.id), session) is None:
        return "No debt with this id."

    return db_remove_debt(filter, session)
