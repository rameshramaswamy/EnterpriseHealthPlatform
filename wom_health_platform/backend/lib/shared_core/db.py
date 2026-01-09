# backend/lib/shared_core/db.py
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy import text
from .config import settings
from .audit import get_logger, user_id_ctx

logger = get_logger("db_core")

# Convert Postgres URL to Async (postgresql:// -> postgresql+asyncpg://)
ASYNC_DB_URL = settings.DATABASE_URL.replace("postgresql://", "postgresql+asyncpg://")

# Async Engine
engine = create_async_engine(
    ASYNC_DB_URL,
    echo=(settings.ENV == "dev"),
    pool_size=settings.DB_POOL_SIZE,
    max_overflow=settings.DB_MAX_OVERFLOW,
    pool_recycle=settings.DB_POOL_RECYCLE,
    pool_pre_ping=True,
)

# Async Session Factory
AsyncSessionLocal = sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False
)

Base = declarative_base()

async def get_db():
    """
    Async Dependency Injection.
    """
    async with AsyncSessionLocal() as session:
        user_id = user_id_ctx.get()
        
        # RLS Injection (Async)
        if user_id and user_id != "anonymous":
            try:
                safe_id = user_id.replace("'", "")
                await session.execute(text(f"SET app.current_user_id = '{safe_id}'"))
            except Exception as e:
                logger.error(f"RLS Error: {e}")
                
        yield session