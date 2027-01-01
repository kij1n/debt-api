import logging
from typing import Annotated

from fastapi import APIRouter, Body, Depends, Query, status
from sqlalchemy.orm import Session

from debt_api.api.template import ResponseTemplate
from debt_api.db import get_session
from debt_api.services.debtors import add_debtor, get_debtor, update_debtor
from debt_api.services.models import DebtorFilter
from debt_api.services.models.debtor import DebtorCreate, DebtorRead, DebtorUpdate

router = APIRouter()
logger = logging.getLogger(__name__)


@router.get("/api/debtor/", response_model=ResponseTemplate)
def api_get_debtor(
    filter: Annotated[DebtorFilter, Query()],
    session: Annotated[Session, Depends(get_session)],
) -> ResponseTemplate[DebtorRead | list[DebtorRead]]:
    data = get_debtor(filter, session)
    return ResponseTemplate(data=data)


@router.post(
    "/api/debtor/", response_model=ResponseTemplate, status_code=status.HTTP_201_CREATED
)
def api_add_debtor(
    body: Annotated[DebtorCreate, Body()],
    session: Annotated[Session, Depends(get_session)],
) -> ResponseTemplate[DebtorRead]:
    data = add_debtor(model=body, session=session)
    return ResponseTemplate(data=data)


@router.get("/api/debtor/{id}", response_model=ResponseTemplate)
def api_get_debtor_by_id(
    id: int, session: Annotated[Session, Depends(get_session)]
) -> ResponseTemplate[DebtorRead | list[DebtorRead]]:
    data = get_debtor(DebtorFilter(id=id), session)
    return ResponseTemplate(data=data)


@router.patch("/api/debtor/{id}", response_model=ResponseTemplate)
def api_update_debtor_by_id(
    id: int,
    body: Annotated[DebtorUpdate, Body()],
    session: Annotated[Session, Depends(get_session)],
) -> ResponseTemplate[DebtorRead]:
    body.id = id
    data = update_debtor(body, session)
    return ResponseTemplate(data=data)


# @router.delete("/api/debtor/{id}", response_model=ResponseTemplate)
# def api_delete_debtor_by_id(id: int, session: Annotated[Session, Depends(get_session)]):
#     pass
