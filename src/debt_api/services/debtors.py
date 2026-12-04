from collections.abc import Sequence

from sqlalchemy.orm import Session

from debt_api.db.debtors import db_add_debtor, db_query_debtor, db_update_debtor
from debt_api.db.models import Debtor
from debt_api.services.models import DebtorFilter, DebtorModel, IncompleteDebtorModel


def get_debtor(
    filter: DebtorFilter, session: Session
) -> None | Debtor | Sequence[Debtor]:
    return db_query_debtor(filter, session)


def add_debtor(model: DebtorModel, session: Session) -> None | Exception | str:
    if type(get_debtor(filter=DebtorFilter(name=model.name), session=session)) in [
        Debtor,
        list[Debtor],
    ]:
        return "Debtor aleady exists."
    return db_add_debtor(model, session)


def update_debtor(
    model: IncompleteDebtorModel, session: Session
) -> str | Exception | DebtorModel:
    if model.id is None:
        return "No id given."
    return db_update_debtor(model, session)
