"""
AI Insights Endpoints
Pattern detection, forecasting, summarization, regime classification
INFORMATION ONLY - all outputs fully explainable
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime
from typing import List, Optional, Dict, Any
from pydantic import BaseModel

from app.db.session import get_db_session
from app.db.models import AIInsight, Asset

router = APIRouter()


# ============================================================================
# SCHEMAS
# ============================================================================

class AIInsightSchema(BaseModel):
    id: str
    asset_symbol: str
    insight_type: str
    model_name: str
    content: str
    confidence_score: float
    source_urls: Optional[List[str]] = None
    timestamp: datetime


class AIExplainabilitySchema(BaseModel):
    """Full AI output with explainability."""
    insight_type: str
    model_name: str
    confidence_score: float
    content: str
    evidence: Optional[Dict[str, Any]] = None
    source_urls: Optional[List[str]] = None
    disagreements: Optional[List[Dict[str, Any]]] = None


class AnalyzeAssetRequest(BaseModel):
    asset_symbol: str
    analysis_type: str  # pattern, prediction, regime, summary


# ============================================================================
# ENDPOINTS
# ============================================================================

@router.post("/analyze")
async def analyze_asset(
    request: AnalyzeAssetRequest,
    db: AsyncSession = Depends(get_db_session),
) -> AIExplainabilitySchema:
    """
    Request AI analysis of an asset.
    
    Analysis types:
    - pattern: Technical pattern recognition
    - prediction: Forecasting
    - regime: Market regime classification
    - summary: Multi-source summary
    
    Returns:
    - Insight with confidence score
    - Full evidence and source citations
    - Model name for transparency
    """
    # Validate asset exists
    asset_query = select(Asset).where(
        Asset.symbol == request.asset_symbol.upper()
    ).limit(1)
    asset_result = await db.execute(asset_query)
    asset = asset_result.scalar_one_or_none()
    
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")
    
    # Validate analysis type
    valid_types = {"pattern", "prediction", "regime", "summary"}
    if request.analysis_type not in valid_types:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid analysis type. Must be one of: {valid_types}",
        )
    
    # TODO: Call AI orchestrator to generate insight
    # For now, return stub response
    
    return AIExplainabilitySchema(
        insight_type=request.analysis_type,
        model_name="aspire-v1-local",
        confidence_score=0.0,  # Will be filled by AI
        content="[Analysis pending implementation]",
        evidence={
            "data_sources": [],
            "feature_importance": {},
        },
        source_urls=[],
        disagreements=[],
    )


@router.get("/insights/{asset_symbol}")
async def get_asset_insights(
    asset_symbol: str,
    insight_type: Optional[str] = Query(None),
    limit: int = Query(10, ge=1, le=100),
    db: AsyncSession = Depends(get_db_session),
) -> List[AIInsightSchema]:
    """
    Get all AI insights for an asset.
    
    Args:
        asset_symbol: Asset to analyze
        insight_type: Filter by type (pattern, prediction, regime, summary)
        limit: Max results
    
    Returns:
        List of insights with full explainability
    """
    # Get asset
    asset_query = select(Asset).where(
        Asset.symbol == asset_symbol.upper()
    ).limit(1)
    asset_result = await db.execute(asset_query)
    asset = asset_result.scalar_one_or_none()
    
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")
    
    # Query insights
    query = select(AIInsight).where(AIInsight.asset_id == asset.id).limit(limit)
    
    if insight_type:
        query = query.where(AIInsight.insight_type == insight_type)
    
    result = await db.execute(query)
    insights = result.scalars().all()
    
    return [
        AIInsightSchema(
            id=i.id,
            asset_symbol=asset.symbol,
            insight_type=i.insight_type,
            model_name=i.model_name,
            content=i.content,
            confidence_score=i.confidence_score,
            source_urls=i.source_urls or [],
            timestamp=i.timestamp,
        )
        for i in insights
    ]


@router.get("/compare-models/{asset_symbol}")
async def compare_model_predictions(
    asset_symbol: str,
    db: AsyncSession = Depends(get_db_session),
) -> Dict[str, Any]:
    """
    Compare predictions from multiple AI models for an asset.
    Shows disagreements explicitly.
    """
    asset_query = select(Asset).where(
        Asset.symbol == asset_symbol.upper()
    ).limit(1)
    asset_result = await db.execute(asset_query)
    asset = asset_result.scalar_one_or_none()
    
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")
    
    # Get predictions from all models
    query = (
        select(AIInsight)
        .where(AIInsight.asset_id == asset.id)
        .where(AIInsight.insight_type == "prediction")
    )
    result = await db.execute(query)
    predictions = result.scalars().all()
    
    # Group by model
    by_model = {}
    for p in predictions:
        if p.model_name not in by_model:
            by_model[p.model_name] = []
        by_model[p.model_name].append({
            "content": p.content,
            "confidence": p.confidence_score,
            "timestamp": p.timestamp.isoformat(),
        })
    
    return {
        "asset": asset.symbol,
        "models": by_model,
        "disagreement_note": "When models disagree, uncertainty is higher. Use with caution.",
    }
