from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from debt_api.api.template import ResponseTemplate
from debt_api.exceptions import (
    DatabaseError,
    InvalidFilter,
    ItemAlreadyExists,
    ItemDoesNotExist,
)


def register_exception_handlers(app: FastAPI):
    @app.exception_handler(ItemAlreadyExists)
    def _item_already_exists(request: Request, exc: ItemAlreadyExists) -> JSONResponse:
        return JSONResponse(
            content=ResponseTemplate(error=exc.msg).model_dump(mode="json"),
            status_code=status.HTTP_409_CONFLICT,
        )

    @app.exception_handler(ItemDoesNotExist)
    def _item_does_not_exist(request: Request, exc: ItemDoesNotExist) -> JSONResponse:
        return JSONResponse(
            content=ResponseTemplate(error=exc.msg).model_dump(mode="json"),
            status_code=status.HTTP_404_NOT_FOUND,
        )

    @app.exception_handler(InvalidFilter)
    def _invalid_filter(request: Request, exc: InvalidFilter) -> JSONResponse:
        return JSONResponse(
            content=ResponseTemplate(error=exc.msg).model_dump(mode="json"),
            status_code=exc.status_code,
        )

    @app.exception_handler(DatabaseError)
    def _database_error(request: Request, exc: DatabaseError) -> JSONResponse:
        return JSONResponse(
            content=ResponseTemplate(error=exc.msg).model_dump(mode="json"),
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    @app.exception_handler(RequestValidationError)
    def _validation_error(
        request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        errors: dict[str, str] = {}
        for err in exc.errors():
            field = ".".join(
                str(p) for p in err["loc"] if p not in ("body", "query", "path")
            )
            errors[field] = err["msg"]

        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            content=ResponseTemplate(error=errors).model_dump(mode="json"),
        )
