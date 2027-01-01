import logging

from sqlalchemy import Select, desc, inspect
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from debt_api.db.mappings import SORT_COLUMNS_DEBT
from debt_api.db.models import Debt
from debt_api.exceptions import DatabaseError
from debt_api.labels import ResponseLabel
from debt_api.services.models import DebtFilter
from debt_api.services.models.filtering import SortDirection

logger = logging.getLogger(__name__)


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


def db_query_debt(filter: DebtFilter, session: Session) -> None | Debt | list[Debt]:
    stmt = _get_debt_stmt(filter)
    try:
        debts = session.scalars(stmt).all()
        if len(debts) == 0:
            return None
        elif len(debts) == 1:
            return debts[0]

        return list(debts)
    except SQLAlchemyError:
        logger.exception("Database error")
        raise DatabaseError(msg=ResponseLabel.db_error)


def db_add_debt(debt: Debt, session: Session) -> None | Debt:
    try:
        session.add(debt)
        session.commit()
        session.refresh(debt)
    except SQLAlchemyError:
        logger.exception("Database error")
        raise DatabaseError(msg=ResponseLabel.db_error)

    logger.info("Added debt with id=%s", debt.id)

    return debt


def db_remove_debt(filter: DebtFilter, session: Session) -> None:
    try:
        stmt = _get_debt_stmt(filter)

        debts = session.scalars(stmt).all()

        for debt in debts:
            session.delete(debt)

        logger.info(
            "Removing debts:"
            + "\n".join(
                f"id={d.id}, debtor_id='{d.debtor_id}', description={d.description}, "
                "direction={d.direction}, date_added={d.date_added}, date_settled={d.date_settled}"
                for d in debts
            )
        )

        session.commit()
    except SQLAlchemyError:
        logger.exception("Database error")
        raise DatabaseError(msg=ResponseLabel.db_error)


def db_update_debt(model: Debt, session: Session) -> Debt:
    try:
        stmt = _get_debt_stmt(DebtFilter(id=model.id))
        debt: Debt = session.scalars(stmt).one()

        for attr in inspect(debt).attrs:
            if attr.key == "id":
                continue
            val = getattr(model, attr.key)
            if val is not None:
                setattr(debt, attr.key, val)

        session.commit()
        session.refresh(debt)

        logger.info(
            "Updated debt (id=%s) info: amount=%s, description=%s, date_added=%s, direction=%s",
            debt.id,
            debt.amount,
            debt.description,
            debt.date_added,
            debt.direction,
        )

        return debt

    except SQLAlchemyError:
        logger.exception("Database error")
        raise DatabaseError(msg=ResponseLabel.db_error)
