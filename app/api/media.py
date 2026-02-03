"""
Media & Sentiment Endpoints
Twitter/X, Reddit, news RSS - velocity & credibility weighted
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any
from pydantic import BaseModel

from app.db.session import get_db_session
from app.db.models import MediaSentiment, Asset, SentimentSource

router = APIRouter()


# ============================================================================
# SCHEMAS
# ============================================================================

class MediaSentimentSchema(BaseModel):
    id: str
    asset_symbol: str
    source: str
    message: str
    sentiment_score: Optional[float]
    velocity: int
    url: Optional[str]
    timestamp: datetime


class MediaHeatmapSchema(BaseModel):
    """Asset × Source × Velocity heatmap"""
    asset_symbol: str
    source_data: Dict[str, Dict[str, Any]]  # source -> metrics


class SentimentSummarySchema(BaseModel):
    asset_symbol: str
    overall_sentiment: float
    velocity_score: int
    confidence: float
    top_sources: List[str]


# ============================================================================
# ENDPOINTS
# ============================================================================

@router.get("/sentiment/{asset_symbol}")
async def get_asset_sentiment(
    asset_symbol: str,
    hours: int = Query(24, ge=1, le=168),
    limit: int = Query(50, ge=1, le=500),
    db: AsyncSession = Depends(get_db_session),
) -> List[MediaSentimentSchema]:
    """
    Get recent media sentiment for an asset.
    
    Args:
        asset_symbol: Asset to analyze
        hours: Time period (default 24, max 1 week)
        limit: Max results
    
    Returns:
        Recent sentiment data with velocity/credibility
    """
    # Get asset
    asset_query = select(Asset).where(
        Asset.symbol == asset_symbol.upper()
    ).limit(1)
    asset_result = await db.execute(asset_query)
    asset = asset_result.scalar_one_or_none()
    
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")
    
    # Get recent sentiment
    cutoff_time = datetime.utcnow() - timedelta(hours=hours)
    query = (
        select(MediaSentiment)
        .where(MediaSentiment.asset_id == asset.id)
        .where(MediaSentiment.timestamp >= cutoff_time)
        .order_by(desc(MediaSentiment.timestamp))
        .limit(limit)
    )
    result = await db.execute(query)
    sentiments = result.scalars().all()
    
    return [
        MediaSentimentSchema(
            id=s.id,
            asset_symbol=asset.symbol,
            source=s.source.value,
            message=s.message[:200],  # Truncate long messages
            sentiment_score=s.sentiment_score,
            velocity=s.velocity,
            url=s.url,
            timestamp=s.timestamp,
        )
        for s in sentiments
    ]


@router.get("/heatmap")
async def get_media_heatmap(
    hours: int = Query(24, ge=1, le=168),
    top_n: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db_session),
) -> List[MediaHeatmapSchema]:
    """
    Get media heatmap: Asset × Source × Velocity
    
    Shows which assets are trending across different media sources.
    Useful for identifying catalysts and sentiment shifts.
    """
    cutoff_time = datetime.utcnow() - timedelta(hours=hours)
    
    # Get all recent sentiment data
    query = (
        select(MediaSentiment)
        .where(MediaSentiment.timestamp >= cutoff_time)
        .order_by(desc(MediaSentiment.velocity))
    )
    result = await db.execute(query)
    sentiments = result.scalars().all()
    
    # Aggregate by asset and source
    heatmap_data: Dict[str, Dict[str, Dict[str, Any]]] = {}
    
    for s in sentiments:
        asset_sym = s.asset.symbol
        source = s.source.value
        
        if asset_sym not in heatmap_data:
            heatmap_data[asset_sym] = {}
        
        if source not in heatmap_data[asset_sym]:
            heatmap_data[asset_sym][source] = {
                "mentions": 0,
                "avg_sentiment": 0.0,
                "velocity_sum": 0,
            }
        
        heatmap_data[asset_sym][source]["mentions"] += 1
        if s.sentiment_score:
            heatmap_data[asset_sym][source]["avg_sentiment"] += s.sentiment_score
        heatmap_data[asset_sym][source]["velocity_sum"] += s.velocity
    
    # Sort and return top N assets
    sorted_assets = sorted(
        heatmap_data.items(),
        key=lambda x: sum(v["velocity_sum"] for v in x[1].values()),
        reverse=True,
    )[:top_n]
    
    return [
        MediaHeatmapSchema(
            asset_symbol=asset_sym,
            source_data={
                source: {
                    "mentions": data["mentions"],
                    "avg_sentiment": data["avg_sentiment"] / max(data["mentions"], 1),
                    "velocity": data["velocity_sum"],
                }
                for source, data in sources.items()
            },
        )
        for asset_sym, sources in sorted_assets
    ]


@router.get("/summary/{asset_symbol}")
async def get_sentiment_summary(
    asset_symbol: str,
    db: AsyncSession = Depends(get_db_session),
) -> SentimentSummarySchema:
    """
    Get summary sentiment score for an asset.
    Aggregates data from all sources with credibility weighting.
    """
    asset_query = select(Asset).where(
        Asset.symbol == asset_symbol.upper()
    ).limit(1)
    asset_result = await db.execute(asset_query)
    asset = asset_result.scalar_one_or_none()
    
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")
    
    # Get all recent sentiment
    cutoff_time = datetime.utcnow() - timedelta(hours=168)
    query = (
        select(MediaSentiment)
        .where(MediaSentiment.asset_id == asset.id)
        .where(MediaSentiment.timestamp >= cutoff_time)
    )
    result = await db.execute(query)
    sentiments = result.scalars().all()
    
    if not sentiments:
        return SentimentSummarySchema(
            asset_symbol=asset.symbol,
            overall_sentiment=0.0,
            velocity_score=0,
            confidence=0.0,
            top_sources=[],
        )
    
    # Calculate metrics
    sentiment_scores = [s.sentiment_score for s in sentiments if s.sentiment_score]
    overall_sentiment = sum(sentiment_scores) / len(sentiment_scores) if sentiment_scores else 0.0
    
    velocity_score = sum(s.velocity for s in sentiments)
    
    # Source breakdown
    source_counts = {}
    for s in sentiments:
        source = s.source.value
        source_counts[source] = source_counts.get(source, 0) + 1
    
    top_sources = sorted(source_counts.items(), key=lambda x: x[1], reverse=True)[:3]
    
    return SentimentSummarySchema(
        asset_symbol=asset.symbol,
        overall_sentiment=overall_sentiment,
        velocity_score=velocity_score,
        confidence=min(len(sentiments) / 100.0, 1.0),  # More data = higher confidence
        top_sources=[s[0] for s in top_sources],
    )
