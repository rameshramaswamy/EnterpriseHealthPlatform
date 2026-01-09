from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from typing import List

from backend.lib.shared_core.db import get_db
from backend.lib.shared_core.security import verify_token
from backend.lib.shared_core.audit import user_id_ctx
from . import schemas, service

router = APIRouter()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token") # URL just for Swagger UI hint

def get_current_user_id(token: str = Depends(oauth2_scheme)) -> str:
    """
    Stateless validation. Only extracts ID.
    Does NOT check if user exists in DB (performance optimization).
    """
    payload = verify_token(token)
    user_id = payload.get("sub")
    
    # Set Audit Context
    user_id_ctx.set(user_id)
    return user_id

@router.post("/logs", response_model=schemas.LogResponse)
def create_symptom_log(
    log: schemas.LogCreate, 
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user_id)
):
    return service.create_log(db, log, user_id)

@router.get("/logs", response_model=List[schemas.LogResponse])
def read_symptom_logs(
    skip: int = 0, 
    limit: int = 50, 
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user_id)
):
    return service.get_logs(db, user_id, skip, limit)