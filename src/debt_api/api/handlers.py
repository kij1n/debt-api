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
    @app.exception_handler(ItemDoesNotExist)
    @app.exception_handler(InvalidFilter)
    @app.exception_handler(DatabaseError)
    def general_handler(
        request: Request, exc: ItemAlreadyExists | InvalidFilter | DatabaseError
    ):
        return JSONResponse(
            content=ResponseTemplate(error=exc.msg).model_dump(mode="json"),
            status_code=exc.status_code,
        )

    @app.exception_handler(RequestValidationError)
    def validation_error_handler(request: Request, exc: RequestValidationError):
        errors: dict[str, str] = {}

        for err in exc.errors():
            field = ".".join(
                str(p) for p in err["loc"] if p not in ("body", "query", "path")
            )
            errors[field] = err["msg"]
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            content=ResponseTemplate(error=errors).model_dump_json(),
        )
