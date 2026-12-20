from debt_api.labels import ResponseLabel


class AppError(Exception):
    def __init__(self, msg: ResponseLabel, code: int):
        self.msg = msg
        self.status_code = code


class ItemAlreadyExists(AppError):
    pass


class ItemDoesNotExist(AppError):
    pass


class InvalidFilter(AppError):
    pass


class DatabaseError(AppError):
    pass
