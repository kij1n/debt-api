from sqlalchemy.orm import Session

from debt_api.db.debtors import db_query_debtor
from debt_api.db.debts import db_add_debt, db_query_debt, db_remove_debt, db_update_debt
from debt_api.db.models import Debt
from debt_api.exceptions import ItemDoesNotExist
from debt_api.labels import ResponseLabel
from debt_api.services.models import DebtFilter, DebtModel, IncompleteDebtModel
from debt_api.services.models.filtering import DebtorFilter


def get_debt(filter: DebtFilter, session: Session) -> DebtModel | list[DebtModel]:
    debt = db_query_debt(filter, session)

    if debt is None:
        raise ItemDoesNotExist(ResponseLabel.no_item_with_this_id)
    if isinstance(debt, list):
        return [DebtModel.model_validate(d) for d in debt]
    return DebtModel.model_validate(debt)


def add_debt(model: DebtModel, session: Session) -> None | DebtModel:
    if db_query_debtor(DebtorFilter(id=model.debtor_id), session) is None:
        raise ItemDoesNotExist(msg=ResponseLabel.debtor_does_not_exist)

    debt = db_add_debt(
        Debt(**model.model_dump(exclude_none=True, by_alias=False)), session
    )

    return DebtModel.model_validate(debt)


def update_debt(model: IncompleteDebtModel, session: Session) -> DebtModel:
    if db_query_debt(DebtFilter(id=model.debtor_id), session) is None:
        raise ItemDoesNotExist(ResponseLabel.no_item_with_this_id)

    debt = db_update_debt(
        Debt(**model.model_dump(exclude_none=True, by_alias=False)), session
    )

    return DebtModel.model_validate(debt)


def delete_debt(filter: DebtFilter, session: Session) -> None:
    if db_query_debt(filter, session) is None:
        raise ItemDoesNotExist(ResponseLabel.no_item_with_this_id)

    return db_remove_debt(filter, session)
