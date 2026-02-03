"""
Asset Endpoints
Market data retrieval: crypto, equities, ETFs, commodities, FX
"""

from fastapi import APIRouter, Query, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from datetime import datetime, timedelta
from typing import Optional, List
from pydantic import BaseModel

from app.db.session import get_db_session
from app.db.models import Asset, PriceData, AssetClass

router = APIRouter()


# ============================================================================
# SCHEMAS
# ============================================================================

class AssetSchema(BaseModel):
    id: str
    symbol: str
    name: str
    asset_class: str


class PriceDataSchema(BaseModel):
timestamp: datetime
open: Optional[float] = None
high: Optional[float] = None
low: Optional[float] = None
close: float
volume: Optional[float] = None
data_source_type: str  # "LIVE_DATA" or "HISTORICAL_DATA"
source_provider: str  # "Binance", "Polygon", etc.
last_updated: datetime


# ============================================================================
# ENDPOINTS
# ============================================================================

@router.get("/list")
async def list_assets(
    asset_class: Optional[str] = Query(None),
    limit: int = Query(100, ge=1, le=500),
    db: AsyncSession = Depends(get_db_session),
) -> List[AssetSchema]:
    """
    List all assets with optional filtering by asset class.
    
    Args:
        asset_class: Filter by asset class (crypto, equity, etf, etc.)
        limit: Max results (default 100, max 500)
    
    Returns:
        List of assets
    """
    query = select(Asset).where(Asset.is_active == True).limit(limit)
    
    if asset_class:
        try:
            asset_class_enum = AssetClass(asset_class.lower())
            query = query.where(Asset.asset_class == asset_class_enum)
        except ValueError:
            raise HTTPException(status_code=400, detail=f"Invalid asset class: {asset_class}")
    
    result = await db.execute(query)
    assets = result.scalars().all()
    
    return [
        AssetSchema(
            id=a.id,
            symbol=a.symbol,
            name=a.name,
            asset_class=a.asset_class.value,
        )
        for a in assets
    ]


@router.get("/{symbol}")
async def get_asset(
    symbol: str,
    db: AsyncSession = Depends(get_db_session),
) -> AssetSchema:
    """
    Get asset by symbol.
    """
    query = select(Asset).where(Asset.symbol == symbol.upper()).limit(1)
    result = await db.execute(query)
    asset = result.scalar_one_or_none()
    
    if not asset:
        raise HTTPException(status_code=404, detail=f"Asset not found: {symbol}")
    
    return AssetSchema(
        id=asset.id,
        symbol=asset.symbol,
        name=asset.name,
        asset_class=asset.asset_class.value,
    )


@router.get("/{symbol}/price-history")
async def get_price_history(
    symbol: str,
    days: int = Query(30, ge=1, le=365),
    db: AsyncSession = Depends(get_db_session),
) -> List[PriceDataSchema]:
    """
    Get historical price data for an asset.
    
    Args:
        symbol: Asset symbol
        days: Historical period (default 30, max 365)
    
    Returns:
        Time-series price data
    """
    # Get asset
    asset_query = select(Asset).where(Asset.symbol == symbol.upper()).limit(1)
    asset_result = await db.execute(asset_query)
    asset = asset_result.scalar_one_or_none()
    
    if not asset:
        raise HTTPException(status_code=404, detail=f"Asset not found: {symbol}")
    
    # Get price history
    cutoff_date = datetime.utcnow() - timedelta(days=days)
    price_query = (
        select(PriceData)
        .where(
            (PriceData.asset_id == asset.id) &
            (PriceData.timestamp >= cutoff_date)
        )
        .order_by(PriceData.timestamp)
    )
    
    result = await db.execute(price_query)
    prices = result.scalars().all()
    
    return [
        PriceDataSchema(
            timestamp=p.timestamp,
            open=p.open,
            high=p.high,
            low=p.low,
            close=p.close,
            volume=p.volume,
            data_source_type="HISTORICAL_DATA",  # Price history is historical
            source_provider=p.source.value,
            last_updated=p.timestamp,
        )
        for p in prices
    ]
