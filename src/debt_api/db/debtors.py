from sqlalchemy import Select, desc, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from debt_api.db.mappings import SORT_COLUMNS_DEBTOR
from debt_api.db.models import Debtor
from debt_api.exceptions import DatabaseError
from debt_api.labels import ResponseLabel
from debt_api.services.models import DebtorFilter, DebtorModel, IncompleteDebtorModel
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
) -> None | DebtorModel | list[DebtorModel]:
    if filter.id is not None or filter.name is not None:
        stmt = _prepare_exclusive_get_stmt(session, filter)
        debtor = session.scalars(stmt).one_or_none()
        return DebtorModel.model_validate(debtor) if debtor else None

    stmt = _prepare_get_stmt(session, filter)
    try:
        debtors = session.scalars(stmt).all()

        if len(debtors) == 0:
            return None
        elif len(debtors) == 1:
            return DebtorModel.model_validate(debtors[0])

        return [DebtorModel.model_validate(debtor) for debtor in debtors]
    except SQLAlchemyError:
        raise DatabaseError(msg=ResponseLabel.db_error)


def db_add_debtor(model: DebtorModel, session: Session) -> DebtorModel | None:
    debtor = Debtor(**model.model_dump(exclude_none=True, by_alias=False))
    try:
        session.add(debtor)
        session.commit()
        session.refresh(debtor)
    except SQLAlchemyError:
        raise DatabaseError(msg=ResponseLabel.db_error)

    return DebtorModel.model_validate(debtor, extra="ignore")


def db_update_debtor(
    model: IncompleteDebtorModel, session: Session
) -> DebtorModel | None:
    try:
        stmt = _prepare_exclusive_get_stmt(
            session, DebtorFilter(id=model.id), wait_for_update=True
        )
        debtor: Debtor = session.scalars(stmt).one()

        for name, val in vars(model).items():
            if val is not None and hasattr(debtor, name):
                setattr(debtor, name, val)

        session.commit()

        return DebtorModel.model_validate(debtor)

    except SQLAlchemyError:
        raise DatabaseError(msg=ResponseLabel.db_error)
