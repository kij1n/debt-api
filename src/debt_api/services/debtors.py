from sqlalchemy.orm import Session

from debt_api.db.debtors import db_add_debtor, db_query_debtor, db_update_debtor
from debt_api.db.models import Debtor
from debt_api.exceptions import ItemAlreadyExists, ItemDoesNotExist
from debt_api.labels import ResponseLabel
from debt_api.services.models import DebtorFilter, DebtorModel, IncompleteDebtorModel


def get_debtor(
    filter: DebtorFilter, session: Session
) -> None | DebtorModel | list[DebtorModel]:
    debtor = db_query_debtor(filter, session)

    if debtor is None:
        raise ItemDoesNotExist(ResponseLabel.no_item_with_this_id)
    elif isinstance(debtor, list):
        return [DebtorModel.model_validate(d) for d in debtor]
    else:
        return DebtorModel.model_validate(debtor)


def add_debtor(model: DebtorModel, session: Session) -> DebtorModel | None:
    if db_query_debtor(filter=DebtorFilter(name=model.name), session=session):
        raise ItemAlreadyExists(msg=ResponseLabel.debtor_already_exists)

    debtor = db_add_debtor(
        Debtor(**model.model_dump(exclude_none=True, by_alias=False)), session
    )

    return DebtorModel.model_validate(debtor) if debtor else None


def update_debtor(model: IncompleteDebtorModel, session: Session) -> DebtorModel | None:
    get_debtor(DebtorFilter(id=model.id), session)

    debtor = db_update_debtor(
        Debtor(**model.model_dump(exclude_none=True, by_alias=False)), session
    )

    return DebtorModel.model_validate(debtor) if debtor else None
