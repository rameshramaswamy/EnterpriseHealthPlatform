# backend/services/user_svc/app/service.py
import asyncio
from concurrent.futures import ThreadPoolExecutor
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from passlib.context import CryptContext
from backend.lib.shared_core.audit import get_logger
from backend.lib.shared_core.exceptions import AppError
from . import models, schemas

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
logger = get_logger("user_svc")
# Create a thread pool for password hashing
cpu_pool = ThreadPoolExecutor()

async def get_user_by_email(db: AsyncSession, email: str):
    result = await db.execute(select(models.User).filter(models.User.email == email))
    return result.scalars().first()

async def create_user(db: AsyncSession, user: schemas.UserCreate):
    # 1. Async Check
    existing_user = await get_user_by_email(db, user.email)
    if existing_user:
        logger.warning("Registration failed: Email exists", extra={"payload": {"email": user.email}})
        raise AppError("Email already registered", "EMAIL_EXISTS", 400)

    # 2. Offload Hashing to ThreadPool (Non-blocking)
    loop = asyncio.get_running_loop()
    hashed_password = await loop.run_in_executor(
        cpu_pool, pwd_context.hash, user.password
    )

    # 3. Create DB Object
    db_user = models.User(
        email=user.email,
        hashed_password=hashed_password,
        full_name=user.full_name,
        health_goal=user.health_goal,
        average_cycle_length=user.average_cycle_length
    )
    
    db.add(db_user)
    await db.commit()
    await db.refresh(db_user)
    
    logger.info("New User Registered", extra={"payload": {"user_id": db_user.id}})
    return db_user

async def authenticate_user(db: AsyncSession, email: str, password: str):
    user = await get_user_by_email(db, email)
    if not user:
        return None
        
    # Offload Verification
    loop = asyncio.get_running_loop()
    is_valid = await loop.run_in_executor(
        cpu_pool, pwd_context.verify, password, user.hashed_password
    )
    
    if not is_valid:
        return None
    return user