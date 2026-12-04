from typing import Annotated

from fastapi import APIRouter, Body, Depends, Query
from sqlalchemy.orm import Session

from debt_api.db import get_session
from debt_api.services.debtors import add_debtor, get_debtor, update_debtor
from debt_api.services.models import DebtorFilter, DebtorModel, IncompleteDebtorModel

router = APIRouter()


@router.get("/api/debtor/")
def api_get_debtor(
    filter: Annotated[DebtorFilter, Query()],
    session: Annotated[Session, Depends(get_session)],
):
    return get_debtor(filter, session)


@router.post("/api/debtor/")
def api_add_debtor(
    body: Annotated[DebtorModel, Body()],
    session: Annotated[Session, Depends(get_session)],
):
    return add_debtor(model=body, session=session)


@router.get("/api/debtor/{id}")
def api_get_debtor_by_id(id: int, session: Annotated[Session, Depends(get_session)]):
    return get_debtor(DebtorFilter(id=id), session)


@router.patch("/api/debtor/{id}")
def api_update_debtor_by_id(
    id: int,
    body: Annotated[IncompleteDebtorModel, Body()],
    session: Annotated[Session, Depends(get_session)],
):
    body.id = id
    return update_debtor(body, session)


@router.delete("/api/debtor/{id}")
def api_delete_debtor_by_id(id: int, session: Annotated[Session, Depends(get_session)]):
    pass
