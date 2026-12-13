from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from debt_api.api.template import ResponseTemplate
from debt_api.exceptions import DatabaseError, InvalidFilter, ItemAlreadyExists


def register_exception_handlers(app: FastAPI):
    @app.exception_handler(ItemAlreadyExists)
    @app.exception_handler(InvalidFilter)
    @app.exception_handler(DatabaseError)
    def general_handler(
        request: Request, exc: ItemAlreadyExists | InvalidFilter | DatabaseError
    ):
        return JSONResponse(
            content=ResponseTemplate(error=exc.msg), status_code=exc.status_code
        )
