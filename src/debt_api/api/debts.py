from typing import Annotated

from fastapi import APIRouter, Body, Depends, Query, status
from sqlalchemy.orm import Session

from debt_api.api.template import ResponseTemplate
from debt_api.db import get_session
from debt_api.services.debts import add_debt, delete_debt, get_debt, update_debt
from debt_api.services.models import DebtFilter
from debt_api.services.models.debt import DebtCreate, DebtRead, DebtUpdate

router = APIRouter()


@router.get("/api/debts/", response_model=ResponseTemplate)
def api_get_debt(
    filter: Annotated[DebtFilter, Query()],
    session: Annotated[Session, Depends(get_session)],
) -> ResponseTemplate[DebtRead | list[DebtRead]]:
    data = get_debt(filter, session)
    return ResponseTemplate(data=data)


@router.post(
    "/api/debts/", response_model=ResponseTemplate, status_code=status.HTTP_201_CREATED
)
def api_add_debt(
    model: Annotated[DebtCreate, Body()],
    session: Annotated[Session, Depends(get_session)],
) -> ResponseTemplate[DebtRead | None]:
    data = add_debt(model, session)
    return ResponseTemplate(data=data)


@router.get("/api/debts/{id}", response_model=ResponseTemplate)
def api_get_debt_by_id(
    id: int,
    session: Annotated[Session, Depends(get_session)],
) -> ResponseTemplate[DebtRead]:
    data = get_debt(DebtFilter(id=id), session)
    return ResponseTemplate(data=data)


@router.patch("/api/debts/{id}", response_model=ResponseTemplate)
def api_update_debt(
    id: int,
    model: Annotated[DebtUpdate, Body()],
    session: Annotated[Session, Depends(get_session)],
) -> ResponseTemplate[DebtRead]:
    model.id = id
    data = update_debt(model, session)
    return ResponseTemplate(data=data)


@router.delete(
    "/api/debts/{id}",
    response_model=None,
    status_code=status.HTTP_204_NO_CONTENT,
)
def api_delete_debt(id: int, session: Annotated[Session, Depends(get_session)]) -> None:
    delete_debt(DebtFilter(id=id), session)
