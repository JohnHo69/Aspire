"""
ASPIRE: Windows Desktop Market Intelligence Platform
FastAPI Bootstrap - Main Entry Point

Safety-First, Local-First, Simulation-Only

Author: Mateo Martinez
Created: 01-02-2026
"""

import asyncio
import logging
import sys
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core.config import get_settings
from app.core.logging import setup_logging
from app.core.safety import SafetyValidator
from app.db.session import init_db, get_session
from app.api.router import router as api_router


# ============================================================================
# LOGGING & STARTUP
# ============================================================================

logger = setup_logging(__name__, level=logging.INFO)
settings = get_settings()
safety = SafetyValidator()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Startup/shutdown lifecycle for FastAPI app.
    
    Startup:
    - Initialize database connection pool
    - Validate safety constraints
    - Start background tasks (data ingestion, etc.)
    
    Shutdown:
    - Graceful shutdown of all async resources
    """
    logger.info("=" * 80)
    logger.info("ASPIRE STARTUP")
    logger.info("=" * 80)
    logger.info(f"Environment: {settings.ENVIRONMENT}")
    logger.info(f"Debug: {settings.DEBUG}")
    logger.info(f"Database: {settings.DATABASE_URL}")
    logger.info(f"Windows OS: {sys.platform == 'win32'}")
    
    # Validate OS
    if not sys.platform.startswith("win"):
        logger.warning("??  ASPIRE is designed for Windows only")
    
    # Validate safety constraints
    safety.validate_trading_disabled()
    logger.info("? Trading disabled constraints validated")
    
    # Validate live data mode (CRITICAL)
    safety.validate_live_data_mode()
    logger.info(f"? Live data mode: {settings.DATA_MODE.value}")
    
    # Initialize database
    try:
        await init_db()
        logger.info("? Database initialized")
    except Exception as e:
        logger.error(f"? Database initialization failed: {e}")
        raise
    
    yield
    
    logger.info("=" * 80)
    logger.info("ASPIRE SHUTDOWN")
    logger.info("=" * 80)


# ============================================================================
# FASTAPI APPLICATION
# ============================================================================

app = FastAPI(
    title="ASPIRE",
    description="Windows Desktop Market Intelligence Platform",
    version="0.1.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json",
    lifespan=lifespan,
)


# ============================================================================
# MIDDLEWARE
# ============================================================================

# CORS for local Tauri frontend (localhost:5173 dev, production build)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["localhost", "127.0.0.1", "tauri://localhost"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Global exception handler for safety violations
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """
    Catch-all exception handler.
    Log all errors for audit trail.
    """
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error", "trace_id": id(exc)},
    )


# ============================================================================
# API ROUTES
# ============================================================================

app.include_router(api_router, prefix="/api", tags=["api"])


# ============================================================================
# HEALTH CHECK
# ============================================================================

@app.get("/api/health")
async def health_check():
    """
    Health check endpoint for Tauri frontend and monitoring.
    """
    session = await get_session()
    try:
        await session.execute("SELECT 1")
        db_status = "healthy"
    except Exception as e:
        logger.error(f"Database health check failed: {e}")
        db_status = "unhealthy"
    finally:
        await session.close()
    
    return {
        "status": "ok",
        "service": "ASPIRE",
        "database": db_status,
        "version": "0.1.0",
        "safety": {
            "trading_enabled": False,
            "simulation_only": True,
            "execution_planning_disabled": True,
        },
    }


# ============================================================================
# ENTRY POINT
# ============================================================================

if __name__ == "__main__":
    import uvicorn
    
    logger.info(f"Starting FastAPI server on {settings.SERVER_HOST}:{settings.SERVER_PORT}")
    
    uvicorn.run(
        "app.main:app",
        host=settings.SERVER_HOST,
        port=settings.SERVER_PORT,
        reload=settings.DEBUG,
        log_level="info",
    )
