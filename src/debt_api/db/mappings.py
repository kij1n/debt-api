from debt_api.db.models import Debt, Debtor
from debt_api.services.models.filtering import SortBy

SORT_COLUMNS_DEBTOR = {SortBy.NAME: Debtor.name, SortBy.DATE_ADDED: Debtor.date_added}
SORT_COLUMNS_DEBT = {
    SortBy.DATE_ADDED: Debt.date_added,
    SortBy.DATE_SETTLED: Debt.date_settled,
    SortBy.AMOUNT: Debt.amount,
    SortBy.DESCRIPTION: Debt.description,
}
