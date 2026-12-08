from typing import Annotated

from fastapi import APIRouter, Body, Depends, Query
from sqlalchemy.orm import Session

from debt_api.api.template import ResponseTemplate
from debt_api.db import get_session
from debt_api.services.debts import add_debt, delete_debt, get_debt, update_debt
from debt_api.services.models import DebtFilter, DebtModel, IncompleteDebtModel

router = APIRouter()


@router.get("/api/debts/", response_model=ResponseTemplate)
def api_get_debt(
    filter: Annotated[DebtFilter, Query()],
    session: Annotated[Session, Depends(get_session)],
):
    data = get_debt(filter, session)
    return ResponseTemplate(data=data)


@router.post("/api/debts/", response_model=ResponseTemplate)
def api_add_debt(
    model: Annotated[DebtModel, Body()],
    session: Annotated[Session, Depends(get_session)],
):
    data = add_debt(model, session)
    return ResponseTemplate(errors=[data])


@router.get("/api/debts/{id}", response_model=ResponseTemplate)
def api_get_debt_by_id(
    id: int,
    filter: Annotated[DebtFilter, Query()],
    session: Annotated[Session, Depends(get_session)],
):
    filter.id = id
    data = get_debt(filter, session)
    return ResponseTemplate(data=data)


@router.patch("/api/debts/{id}", response_model=ResponseTemplate)
def api_update_debt(
    id: int,
    model: Annotated[IncompleteDebtModel, Body()],
    session: Annotated[Session, Depends(get_session)],
):
    model.id = id
    data = update_debt(model, session)
    if isinstance(data, DebtModel):
        return ResponseTemplate(data=data)
    else:
        return ResponseTemplate(errors=[data])


@router.delete("/api/debts/{id}", response_model=ResponseTemplate)
def api_delete_debt(id: int, session: Annotated[Session, Depends(get_session)]):
    data = delete_debt(DebtFilter(id=id), session)
    if isinstance(data, DebtModel):
        return ResponseTemplate(data=data)
    else:
        return ResponseTemplate(errors=[data])
