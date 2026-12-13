from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from debt_api.api.template import ResponseTemplate
from debt_api.db import get_session
from debt_api.services.health import is_healthy

router = APIRouter()


@router.get("/api/health")
def healthcheck(session: Annotated[Session, Depends(get_session)]):
    if is_healthy(session):
        return ResponseTemplate(data=["healthy"])
    else:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database not connected",
        )
