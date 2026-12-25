from sqlalchemy import Select, desc
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from debt_api.db.mappings import SORT_COLUMNS_DEBT
from debt_api.db.models import Debt
from debt_api.exceptions import DatabaseError
from debt_api.labels import ResponseLabel
from debt_api.services.models import DebtFilter, DebtModel, IncompleteDebtModel
from debt_api.services.models.filtering import SortDirection


def _get_debt_stmt(filter: DebtFilter):
    stmt = Select(Debt)

    if filter.amount_min is not None:
        stmt = stmt.where(Debt.amount >= filter.amount_min)
    if filter.amount_max is not None:
        stmt = stmt.where(Debt.amount <= filter.amount_max)
    if filter.date_from is not None:
        stmt = stmt.where(Debt.date_added >= filter.date_from)
    if filter.date_to is not None:
        stmt = stmt.where(Debt.date_added <= filter.date_to)
    if filter.id is not None:
        stmt = stmt.where(Debt.id == filter.id)
    if filter.debtor_id is not None:
        stmt = stmt.where(Debt.debtor_id == filter.debtor_id)

    if filter.sort_direction == SortDirection.DESC:
        stmt = stmt.order_by(desc(SORT_COLUMNS_DEBT[filter.sort_by]))
    else:
        stmt = stmt.order_by(SORT_COLUMNS_DEBT[filter.sort_by])

    if filter.limit is not None:
        stmt = stmt.limit(filter.limit)
    if filter.offset is not None:
        stmt = stmt.offset(filter.offset)

    return stmt


def db_query_debt(
    filter: DebtFilter, session: Session
) -> None | DebtModel | list[DebtModel]:
    stmt = _get_debt_stmt(filter)
    try:
        debts = session.scalars(stmt).all()
        if len(debts) == 0:
            return None
        elif len(debts) == 1:
            return DebtModel.model_validate(debts[0])

        return [DebtModel.model_validate(debt) for debt in debts]
    except SQLAlchemyError:
        raise DatabaseError(msg=ResponseLabel.db_error)


def db_add_debt(model: DebtModel, session: Session) -> None | DebtModel:
    debt = Debt(**model.model_dump(by_alias=False))

    try:
        session.add(debt)
        session.commit()
        session.refresh(debt)
    except SQLAlchemyError:
        raise DatabaseError(msg=ResponseLabel.db_error)

    return DebtModel.model_validate(debt, extra="ignore")


def db_remove_debt(filter: DebtFilter, session: Session) -> None:
    try:
        stmt = _get_debt_stmt(filter)

        debts = session.scalars(stmt).all()

        for debt in debts:
            session.delete(debt)

        session.commit()
    except SQLAlchemyError:
        raise DatabaseError(msg=ResponseLabel.db_error)


def db_update_debt(model: IncompleteDebtModel, session: Session) -> DebtModel:
    try:
        stmt = _get_debt_stmt(DebtFilter(id=model.id))
        debt: Debt = session.scalars(stmt).one()

        for name, val in vars(model).items():
            if val is not None and hasattr(debt, name):
                setattr(debt, name, val)

        session.commit()
        return DebtModel.model_validate(debt)

    except SQLAlchemyError:
        raise DatabaseError(msg=ResponseLabel.db_error)
