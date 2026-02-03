"""
Health Check Endpoints
"""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text

from app.db.session import get_db_session

router = APIRouter()


@router.get("")
async def health_check(db: AsyncSession = Depends(get_db_session)):
    """
    Full health check with database verification.
    """
    try:
        await db.execute(text("SELECT 1"))
    except Exception as e:
        return {
            "status": "unhealthy",
            "database": "error",
            "error": str(e),
        }
    
    return {
        "status": "healthy",
        "service": "ASPIRE",
        "database": "ok",
        "safety": {
            "trading_enabled": False,
            "simulation_only": True,
            "execution_planning_disabled": True,
        },
    }
