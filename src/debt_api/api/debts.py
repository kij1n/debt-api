from typing import Annotated

from fastapi import APIRouter, Body, Depends, Query
from sqlalchemy.orm import Session

from debt_api.db import get_session
from debt_api.services.debts import add_debt, delete_debt, get_debt, update_debt
from debt_api.services.models import DebtFilter, DebtModel, IncompleteDebtModel

router = APIRouter()


@router.get("/api/debts/")
def api_get_debt(
    filter: Annotated[DebtFilter, Query()],
    session: Annotated[Session, Depends(get_session)],
):
    return get_debt(filter, session)


@router.post("/api/debts/")
def api_add_debt(
    model: Annotated[DebtModel, Body()],
    session: Annotated[Session, Depends(get_session)],
):
    return add_debt(model, session)


@router.get("/api/debts/{id}")
def api_get_debt_by_id(
    id: int,
    filter: Annotated[DebtFilter, Query()],
    session: Annotated[Session, Depends(get_session)],
):
    filter.id = id
    return get_debt(filter, session)


@router.patch("/api/debts/{id}")
def api_update_debt(
    id: int,
    model: Annotated[IncompleteDebtModel, Body()],
    session: Annotated[Session, Depends(get_session)],
):
    model.id = id
    return update_debt(model, session)


@router.delete("/api/debts/{id}")
def api_delete_debt(id: int, session: Annotated[Session, Depends(get_session)]):
    return delete_debt(DebtFilter(id=id), session)
