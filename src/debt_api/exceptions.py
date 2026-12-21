from debt_api.labels import ResponseLabel


class AppError(Exception):
    def __init__(self, msg: ResponseLabel):
        self.msg = msg


class ItemAlreadyExists(AppError):
    pass


class ItemDoesNotExist(AppError):
    pass


class InvalidFilter(AppError):
    def __init__(self, msg: ResponseLabel, status_code: int):
        super().__init__(msg)
        self.status_code = status_code


class DatabaseError(AppError):
    pass
