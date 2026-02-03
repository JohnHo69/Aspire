"""
API Router
Main endpoint aggregator for all API routes.
"""

from fastapi import APIRouter

# Import sub-routers
from app.api.health import router as health_router
from app.api.assets import router as assets_router
from app.api.simulation import router as simulation_router
from app.api.ai import router as ai_router
from app.api.media import router as media_router
from app.api.assistant import router as assistant_router

# Create main API router
router = APIRouter()

# Include sub-routers
router.include_router(health_router, prefix="/health", tags=["health"])
router.include_router(assets_router, prefix="/assets", tags=["assets"])
router.include_router(simulation_router, prefix="/simulation", tags=["simulation"])
router.include_router(ai_router, prefix="/ai", tags=["ai"])
router.include_router(media_router, prefix="/media", tags=["media"])
router.include_router(assistant_router, prefix="/assistant", tags=["assistant"])
