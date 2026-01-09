# backend/services/user_svc/app/api.py
from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from backend.lib.shared_core.db import get_db
from backend.lib.shared_core.security import create_access_token, verify_token
from backend.lib.shared_core.audit import user_id_ctx
from . import schemas, service, models
from backend.lib.shared_core.limiter import limiter

router = APIRouter()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

async def get_current_user(token: str = Depends(oauth2_scheme), db: AsyncSession = Depends(get_db)):
    payload = verify_token(token)
    user_id = payload.get("sub")
    user_id_ctx.set(user_id)
    
    # Async Query
    result = await db.execute(select(models.User).filter(models.User.id == user_id))
    user = result.scalars().first()
    
    if user is None:
        raise HTTPException(status_code=401, detail="User not found")
    return user

@router.post("/register", response_model=schemas.UserResponse)
async def register(user: schemas.UserCreate, db: AsyncSession = Depends(get_db)):
    # Await the async service
    return await service.create_user(db, user)

@router.post("/token", response_model=schemas.Token)
@limiter.limit("5/minute")
async def login(request: Request, form_data: schemas.UserLogin, db: AsyncSession = Depends(get_db)):
    user = await service.authenticate_user(db, form_data.email, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
        )
    
    access_token = create_access_token(data={"sub": user.id, "role": "user"})
    user_id_ctx.set(user.id) 
    return {"access_token": access_token, "token_type": "bearer"}

@router.get("/me", response_model=schemas.UserResponse)
async def read_users_me(current_user: schemas.UserResponse = Depends(get_current_user)):
    return current_user