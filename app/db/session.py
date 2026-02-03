"""
Async SQLAlchemy Database Session Management
PostgreSQL + asyncpg
"""

import logging
from typing import AsyncGenerator, Optional

from sqlalchemy.ext.asyncio import (
    create_async_engine,
    AsyncSession,
    async_sessionmaker,
    AsyncEngine,
)
from sqlalchemy.pool import NullPool, QueuePool

from app.core.config import get_settings

logger = logging.getLogger(__name__)

# Global engine and session factory
_engine: Optional[AsyncEngine] = None
_async_session_maker: Optional[async_sessionmaker] = None


async def init_db() -> None:
    """
    Initialize async database engine and session factory.
    Called on application startup.
    """
    global _engine, _async_session_maker
    
    settings = get_settings()
    
    logger.info(f"Initializing async database engine: {settings.DATABASE_URL}")
    
    # Create async engine with connection pooling
    _engine = create_async_engine(
        settings.DATABASE_URL,
        echo=settings.DATABASE_ECHO,
        pool_size=settings.DATABASE_POOL_SIZE,
        max_overflow=settings.DATABASE_MAX_OVERFLOW,
        pool_recycle=settings.DATABASE_POOL_RECYCLE,
        pool_pre_ping=True,  # Verify connections before use
        connect_args={
            "timeout": 30,
            "command_timeout": 30,
        },
    )
    
    # Create async session factory
    _async_session_maker = async_sessionmaker(
        _engine,
        class_=AsyncSession,
        expire_on_commit=False,
        autocommit=False,
        autoflush=False,
    )
    
    logger.info("? Async database engine initialized")


async def get_session() -> AsyncSession:
    """
    Get new async database session.
    Use in dependency injection or context managers.
    
    Example:
        async with get_session() as session:
            result = await session.execute(select(User))
    """
    if _async_session_maker is None:
        raise RuntimeError("Database not initialized. Call init_db() first.")
    
    return _async_session_maker()


async def close_db() -> None:
    """
    Close database engine and connections.
    Called on application shutdown.
    """
    global _engine
    
    if _engine is None:
        return
    
    logger.info("Closing database connections...")
    await _engine.dispose()
    _engine = None
    logger.info("? Database connections closed")


# FastAPI dependency
async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """
    FastAPI dependency for injecting database sessions.
    
    Usage:
        @router.get("/users")
        async def list_users(db: AsyncSession = Depends(get_db_session)):
            result = await db.execute(select(User))
            return result.scalars().all()
    """
    async with get_session() as session:
        try:
            yield session
            await session.commit()
        except Exception as e:
            await session.rollback()
            logger.error(f"Database session error: {e}")
            raise
        finally:
            await session.close()
