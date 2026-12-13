from fastapi import FastAPI

from debt_api.api.debtors import router as debtor_router
from debt_api.api.debts import router as debt_router
from debt_api.api.handlers import register_exception_handlers
from debt_api.api.health import router as main_router

app = FastAPI()
app.include_router(debtor_router)
app.include_router(main_router)
app.include_router(debt_router)

register_exception_handlers(app)
