from sqlalchemy import Select, desc, inspect, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from debt_api.db.mappings import SORT_COLUMNS_DEBTOR
from debt_api.db.models import Debtor
from debt_api.exceptions import DatabaseError
from debt_api.labels import ResponseLabel
from debt_api.services.models import DebtorFilter
from debt_api.services.models.filtering import SortDirection


def _prepare_get_stmt(session: Session, filter: DebtorFilter) -> Select:
    stmt = select(Debtor)

    if filter.date_from is not None:
        stmt = stmt.where(Debtor.date_added >= filter.date_from)
    if filter.date_to is not None:
        stmt = stmt.where(Debtor.date_added <= filter.date_to)
    if filter.limit is not None:
        stmt = stmt.limit(filter.limit)
    if filter.offset is not None:
        stmt = stmt.offset(filter.offset)

    if filter.sort_direction == SortDirection.DESC:
        stmt = stmt.order_by(desc(SORT_COLUMNS_DEBTOR[filter.sort_by]))
    else:
        stmt = stmt.order_by(SORT_COLUMNS_DEBTOR[filter.sort_by])

    return stmt


def _prepare_exclusive_get_stmt(
    session: Session, filter: DebtorFilter, wait_for_update: bool = False
) -> Select:
    stmt = select(Debtor)

    if filter.id is not None:
        stmt = stmt.where(Debtor.id == filter.id)

    if filter.name is not None:
        stmt = stmt.where(Debtor.name == filter.name)

    if wait_for_update:
        stmt = stmt.with_for_update()

    return stmt


def db_query_debtor(
    filter: DebtorFilter, session: Session
) -> None | Debtor | list[Debtor]:
    if filter.id is not None or filter.name is not None:
        stmt = _prepare_exclusive_get_stmt(session, filter)
        return session.scalars(stmt).one_or_none()

    stmt = _prepare_get_stmt(session, filter)
    try:
        debtors = session.scalars(stmt).all()

        if len(debtors) == 0:
            return None
        elif len(debtors) == 1:
            return debtors[0]

        return list(debtors)
    except SQLAlchemyError:
        raise DatabaseError(msg=ResponseLabel.db_error)


def db_add_debtor(debtor: Debtor, session: Session) -> Debtor | None:
    try:
        session.add(debtor)
        session.commit()
        session.refresh(debtor)
    except SQLAlchemyError:
        raise DatabaseError(msg=ResponseLabel.db_error)

    return debtor


def db_update_debtor(model: Debtor, session: Session) -> Debtor | None:
    try:
        stmt = _prepare_exclusive_get_stmt(
            session, DebtorFilter(id=model.id), wait_for_update=True
        )
        debtor: Debtor = session.scalars(stmt).one()

        for attr in inspect(debtor).attrs:
            if attr.key == "id":
                continue
            val = getattr(model, attr.key)
            if val is not None:
                setattr(debtor, attr.key, val)

        session.commit()
        session.refresh(debtor)

        return debtor

    except SQLAlchemyError:
        raise DatabaseError(msg=ResponseLabel.db_error)
