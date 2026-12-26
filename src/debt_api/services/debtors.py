from sqlalchemy.orm import Session

from debt_api.db.debtors import db_add_debtor, db_query_debtor, db_update_debtor
from debt_api.exceptions import ItemAlreadyExists, ItemDoesNotExist
from debt_api.labels import ResponseLabel
from debt_api.services.models import DebtorFilter, DebtorModel, IncompleteDebtorModel


def get_debtor(
    filter: DebtorFilter, session: Session
) -> None | DebtorModel | list[DebtorModel]:
    debtor = db_query_debtor(filter, session)

    if debtor is None:
        raise ItemDoesNotExist(ResponseLabel.no_item_with_this_id)

    return debtor


def add_debtor(model: DebtorModel, session: Session) -> DebtorModel | None:
    if db_query_debtor(filter=DebtorFilter(name=model.name), session=session):
        raise ItemAlreadyExists(msg=ResponseLabel.debtor_already_exists)
    return db_add_debtor(model, session)


def update_debtor(model: IncompleteDebtorModel, session: Session) -> DebtorModel | None:
    get_debtor(DebtorFilter(id=model.id), session)

    return db_update_debtor(model, session)
