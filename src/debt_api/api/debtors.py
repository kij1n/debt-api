from typing import Annotated

from fastapi import APIRouter, Body, Depends, Query, Response, status
from sqlalchemy.orm import Session

from debt_api.api.template import ResponseTemplate
from debt_api.db import get_session
from debt_api.services.debtors import add_debtor, get_debtor, update_debtor
from debt_api.services.models import DebtorFilter, DebtorModel, IncompleteDebtorModel

router = APIRouter()


@router.get("/api/debtor/", response_model=ResponseTemplate)
def api_get_debtor(
    filter: Annotated[DebtorFilter, Query()],
    session: Annotated[Session, Depends(get_session)],
) -> ResponseTemplate[DebtorModel | list[DebtorModel]]:
    data = get_debtor(filter, session)
    return ResponseTemplate(data=data)


@router.post(
    "/api/debtor/", response_model=ResponseTemplate, status_code=status.HTTP_201_CREATED
)
def api_add_debtor(
    body: Annotated[DebtorModel, Body()],
    session: Annotated[Session, Depends(get_session)],
    response: Response,
) -> ResponseTemplate[DebtorModel]:
    data = add_debtor(model=body, session=session)
    return ResponseTemplate(data=data)


@router.get("/api/debtor/{id}", response_model=ResponseTemplate)
def api_get_debtor_by_id(
    id: int, session: Annotated[Session, Depends(get_session)]
) -> ResponseTemplate[DebtorModel | list[DebtorModel]]:
    data = get_debtor(DebtorFilter(id=id), session)
    return ResponseTemplate(data=data)


@router.patch("/api/debtor/{id}", response_model=ResponseTemplate)
def api_update_debtor_by_id(
    id: int,
    body: Annotated[IncompleteDebtorModel, Body()],
    session: Annotated[Session, Depends(get_session)],
) -> ResponseTemplate[DebtorModel]:
    body.id = id
    data = update_debtor(body, session)
    return ResponseTemplate(data=data)


# @router.delete("/api/debtor/{id}", response_model=ResponseTemplate)
# def api_delete_debtor_by_id(id: int, session: Annotated[Session, Depends(get_session)]):
#     pass
