import logging

from sqlalchemy.orm import Session

from debt_api.db.debtors import db_query_debtor
from debt_api.db.debts import db_add_debt, db_query_debt, db_remove_debt, db_update_debt
from debt_api.db.models import Debt
from debt_api.exceptions import ItemDoesNotExist
from debt_api.labels import ResponseLabel
from debt_api.services.models import DebtFilter
from debt_api.services.models.debt import DebtCreate, DebtRead, DebtUpdate
from debt_api.services.models.filtering import DebtorFilter

logger = logging.getLogger(__name__)


def get_debt(filter: DebtFilter, session: Session) -> DebtRead | list[DebtRead]:
    debt = db_query_debt(filter, session)

    if debt is None:
        logger.info(f"No debt matches given filter: {filter.model_dump()}")
        raise ItemDoesNotExist(ResponseLabel.no_item_with_this_id)
    if isinstance(debt, list):
        return [DebtRead.model_validate(d) for d in debt]
    return DebtRead.model_validate(debt)


def add_debt(model: DebtCreate, session: Session) -> None | DebtRead:
    if db_query_debtor(DebtorFilter(id=model.debtor_id), session) is None:
        logger.info("No debtor with this id (id=%s)", model.debtor_id)
        raise ItemDoesNotExist(msg=ResponseLabel.debtor_does_not_exist)

    debt = db_add_debt(
        Debt(**model.model_dump(exclude_none=True, by_alias=False)), session
    )

    return DebtRead.model_validate(debt)


def update_debt(model: DebtUpdate, session: Session) -> DebtRead:
    if db_query_debt(DebtFilter(id=model.id), session) is None:
        logger.info("No debt with this id (id=%s)", model.id)
        raise ItemDoesNotExist(ResponseLabel.no_item_with_this_id)

    debt = db_update_debt(
        Debt(**model.model_dump(exclude_none=True, by_alias=False)), session
    )

    return DebtRead.model_validate(debt)


def delete_debt(filter: DebtFilter, session: Session) -> None:
    if db_query_debt(filter, session) is None:
        logger.info("No debt with this id (id=%s)", filter.id)
        raise ItemDoesNotExist(ResponseLabel.no_item_with_this_id)

    return db_remove_debt(filter, session)
