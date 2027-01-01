import logging

from sqlalchemy.orm import Session

from debt_api.db.debtors import db_add_debtor, db_query_debtor, db_update_debtor
from debt_api.db.models import Debtor
from debt_api.exceptions import ItemAlreadyExists, ItemDoesNotExist
from debt_api.labels import ResponseLabel
from debt_api.services.models import DebtorFilter
from debt_api.services.models.debtor import DebtorCreate, DebtorRead, DebtorUpdate

logger = logging.getLogger(__name__)


def get_debtor(
    filter: DebtorFilter, session: Session
) -> None | DebtorRead | list[DebtorRead]:
    debtor = db_query_debtor(filter, session)

    if debtor is None:
        logger.info(
            f"No debtor matches given filter: {filter.model_dump(exclude={'sort_by', 'sort_direction', 'limit', 'p'})}"
        )
        raise ItemDoesNotExist(ResponseLabel.no_item_with_this_id)
    elif isinstance(debtor, list):
        return [DebtorRead.model_validate(d) for d in debtor]
    else:
        return DebtorRead.model_validate(debtor)


def add_debtor(model: DebtorCreate, session: Session) -> DebtorRead | None:
    if db_query_debtor(filter=DebtorFilter(name=model.name), session=session):
        logger.info("Debtor with this name already exists (name=%s)", model.name)
        raise ItemAlreadyExists(msg=ResponseLabel.debtor_already_exists)

    debtor = db_add_debtor(
        Debtor(**model.model_dump(exclude_none=True, by_alias=False)), session
    )

    return DebtorRead.model_validate(debtor) if debtor else None


def update_debtor(model: DebtorUpdate, session: Session) -> DebtorRead | None:
    get_debtor(DebtorFilter(id=model.id), session)

    debtor = db_update_debtor(
        Debtor(**model.model_dump(exclude_none=True, by_alias=False)), session
    )

    return DebtorRead.model_validate(debtor) if debtor else None
