from typing import Annotated

from fastapi import APIRouter, Body, Depends, Query, status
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
) -> ResponseTemplate[DebtModel | list[DebtModel]]:
    data = get_debt(filter, session)
    return ResponseTemplate(data=data)


@router.post(
    "/api/debts/", response_model=ResponseTemplate, status_code=status.HTTP_201_CREATED
)
def api_add_debt(
    model: Annotated[DebtModel, Body()],
    session: Annotated[Session, Depends(get_session)],
) -> ResponseTemplate[DebtModel | None]:
    data = add_debt(model, session)
    return ResponseTemplate(data=data)


@router.get("/api/debts/{id}", response_model=ResponseTemplate)
def api_get_debt_by_id(
    id: int,
    filter: Annotated[DebtFilter, Query()],
    session: Annotated[Session, Depends(get_session)],
) -> ResponseTemplate[DebtModel | list[DebtModel]]:
    filter.id = id
    data = get_debt(filter, session)
    return ResponseTemplate(data=data)


@router.patch("/api/debts/{id}", response_model=ResponseTemplate)
def api_update_debt(
    id: int,
    model: Annotated[IncompleteDebtModel, Body()],
    session: Annotated[Session, Depends(get_session)],
) -> ResponseTemplate[DebtModel]:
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
