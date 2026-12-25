from enum import StrEnum


class ResponseLabel(StrEnum):
    debtor_already_exists = "Debtor alredy exists."
    debtor_does_not_exist = "Given debtor does not exist."
    debt_does_not_exist = "Debt does not exist."
    no_id = "No id given in filter."
    no_item_with_this_id = "No item with this id."
    db_error = "Database error occured."
    no_db_connection = "Database not connected."
