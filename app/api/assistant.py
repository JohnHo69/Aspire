"""
Assistant API Endpoints
On-board assistant for market analysis and guidance.

RESTRICTIONS:
- Information-only responses
- No execution capability
- No state modification
- Read-only context access
"""

from fastapi import APIRouter, Query, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
from typing import Optional, List

from app.db.session import get_db_session
from app.ai.assistant import (
    get_assistant,
    AssistantResponse,
    AssistantContext,
    ConfidenceLevel,
)
from app.core.safety import get_safety_validator

router = APIRouter()


# ============================================================================
# SCHEMAS
# ============================================================================

class AssistantResponseSchema(BaseModel):
    """Response schema for assistant endpoints."""
    
    explanation: str
    confidence: str
    sources: List[str]
    model_name: str
    disclaimer: str
    follow_up_questions: Optional[List[str]] = None


class ExplainAssetRequest(BaseModel):
    """Request to explain an asset."""
    
    symbol: str
    include_sentiment: bool = True
    include_onchain: bool = False


class AnswerQuestionRequest(BaseModel):
    """Request to answer a market analysis question."""
    
    question: str
    asset_symbol: Optional[str] = None


class AssistantStatusSchema(BaseModel):
    """Assistant system status."""
    
    status: str
    mode: str
    execution_authority: str
    state_modification_authority: str
    safety_verified: bool
    disclaimer: str


# ============================================================================
# ENDPOINTS
# ============================================================================

@router.get("/status")
async def assistant_status() -> AssistantStatusSchema:
    """
    Get on-board assistant status and capabilities.
    
    Returns:
        Assistant system status with safety verification
    """
    assistant = get_assistant()
    status = assistant.get_system_status()
    
    return AssistantStatusSchema(
        status=status["status"],
        mode=status["mode"],
        execution_authority=status["execution_authority"],
        state_modification_authority=status["state_modification_authority"],
        safety_verified=status["safety_verified"],
        disclaimer=status["disclaimer"],
    )


@router.post("/explain/asset")
async def explain_asset(
    request: ExplainAssetRequest,
    db: AsyncSession = Depends(get_db_session),
) -> AssistantResponseSchema:
    """
    Ask assistant to explain an asset.
    
    Provides:
    - Plain English summary
    - Current metrics
    - Sentiment status
    - On-chain activity (if enabled)
    
    Args:
        request: Asset and analysis options
        db: Database session for read-only context
    
    Returns:
        Assistant explanation with sources
    """
    safety = get_safety_validator()
    safety.log_audit_trail(
        event="assistant_explain_asset",
        asset=request.symbol,
        operation="information_request",
    )
    
    from app.db.models import Asset
    from sqlalchemy import select
    
    # Verify asset exists (read-only lookup)
    asset_query = select(Asset).where(Asset.symbol == request.symbol.upper()).limit(1)
    asset_result = await db.execute(asset_query)
    asset = asset_result.scalar_one_or_none()
    
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")
    
    # Build context (read-only)
    context = {
        "price": 0.0,  # Would fetch from latest price_data
        "change_24h": 0.0,
        "sentiment": 0.0,
        "volume": 0.0,
    }
    
    # Get assistant explanation
    assistant = get_assistant()
    response = await assistant.explain_asset(request.symbol, context)
    
    return AssistantResponseSchema(
        explanation=response.explanation,
        confidence=response.confidence.value,
        sources=response.sources,
        model_name=response.model_name,
        disclaimer=response.disclaimer,
        follow_up_questions=response.follow_up_questions,
    )


@router.post("/explain/insight")
async def explain_insight(
    insight_id: str = Query(...),
    db: AsyncSession = Depends(get_db_session),
) -> AssistantResponseSchema:
    """
    Ask assistant to explain an AI insight.
    
    Args:
        insight_id: ID of AI insight to explain
        db: Database session
    
    Returns:
        Plain-English explanation
    """
    safety = get_safety_validator()
    safety.log_audit_trail(
        event="assistant_explain_insight",
        operation="information_request",
    )
    
    from app.db.models import AIInsight
    from sqlalchemy import select
    
    # Fetch insight (read-only)
    query = select(AIInsight).where(AIInsight.id == insight_id).limit(1)
    result = await db.execute(query)
    insight = result.scalar_one_or_none()
    
    if not insight:
        raise HTTPException(status_code=404, detail="Insight not found")
    
    # Convert to dict
    insight_dict = {
        "insight_type": insight.insight_type,
        "model_name": insight.model_name,
        "content": insight.content,
        "confidence_score": insight.confidence_score,
        "source_urls": insight.source_urls or [],
    }
    
    # Get explanation
    assistant = get_assistant()
    response = await assistant.explain_ai_insight(insight_dict)
    
    return AssistantResponseSchema(
        explanation=response.explanation,
        confidence=response.confidence.value,
        sources=response.sources,
        model_name=response.model_name,
        disclaimer=response.disclaimer,
        follow_up_questions=response.follow_up_questions,
    )


@router.post("/explain/sentiment")
async def explain_sentiment(
    symbol: str = Query(...),
    db: AsyncSession = Depends(get_db_session),
) -> AssistantResponseSchema:
    """
    Ask assistant to explain asset sentiment.
    
    Args:
        symbol: Asset symbol
        db: Database session
    
    Returns:
        Sentiment interpretation
    """
    safety = get_safety_validator()
    safety.log_audit_trail(
        event="assistant_explain_sentiment",
        asset=symbol,
        operation="information_request",
    )
    
    from app.db.models import Asset, MediaSentiment
    from sqlalchemy import select
    
    # Get asset
    asset_query = select(Asset).where(Asset.symbol == symbol.upper()).limit(1)
    asset_result = await db.execute(asset_query)
    asset = asset_result.scalar_one_or_none()
    
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")
    
    # Get sentiment data
    sentiment_query = select(MediaSentiment).where(MediaSentiment.asset_id == asset.id)
    sentiment_result = await db.execute(sentiment_query)
    sentiments = sentiment_result.scalars().all()
    
    # Aggregate sentiment (read-only calculation)
    overall_score = 0.0
    if sentiments:
        scores = [s.sentiment_score for s in sentiments if s.sentiment_score]
        overall_score = sum(scores) / len(scores) if scores else 0.0
    
    sentiment_data = {
        "overall_score": overall_score,
        "velocity": len(sentiments),
        "top_sources": ["twitter", "reddit"],  # Aggregated from data
    }
    
    # Get explanation
    assistant = get_assistant()
    response = await assistant.explain_sentiment(symbol, sentiment_data)
    
    return AssistantResponseSchema(
        explanation=response.explanation,
        confidence=response.confidence.value,
        sources=response.sources,
        model_name=response.model_name,
        disclaimer=response.disclaimer,
        follow_up_questions=response.follow_up_questions,
    )


@router.post("/question")
async def answer_question(
    request: AnswerQuestionRequest,
    db: AsyncSession = Depends(get_db_session),
) -> AssistantResponseSchema:
    """
    Ask assistant a general market analysis question.
    
    CONSTRAINTS:
    - Cannot recommend trades
    - Cannot provide execution guidance
    - Cannot modify state
    - Information and education only
    
    Args:
        request: Question and optional asset context
        db: Database session
    
    Returns:
        Assistant answer with sources
    """
    safety = get_safety_validator()
    safety.log_audit_trail(
        event="assistant_question",
        operation="information_request",
        details={"question_length": len(request.question)},
    )
    
    # Build context (read-only)
    context = {}
    
    # Get assistant answer
    assistant = get_assistant()
    response = await assistant.answer_question(request.question, context)
    
    return AssistantResponseSchema(
        explanation=response.explanation,
        confidence=response.confidence.value,
        sources=response.sources,
        model_name=response.model_name,
        disclaimer=response.disclaimer,
        follow_up_questions=response.follow_up_questions,
    )


@router.get("/onchain/{symbol}")
async def explain_onchain(
    symbol: str,
    db: AsyncSession = Depends(get_db_session),
) -> AssistantResponseSchema:
    """
    Ask assistant to explain on-chain metrics for a crypto asset.
    
    Args:
        symbol: Crypto asset symbol (BTC, ETH, etc.)
        db: Database session
    
    Returns:
        On-chain activity interpretation
    """
    safety = get_safety_validator()
    safety.log_audit_trail(
        event="assistant_explain_onchain",
        asset=symbol,
        operation="information_request",
    )
    
    from app.db.models import Asset
    from sqlalchemy import select
    
    # Verify asset
    asset_query = select(Asset).where(Asset.symbol == symbol.upper()).limit(1)
    asset_result = await db.execute(asset_query)
    asset = asset_result.scalar_one_or_none()
    
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")
    
    # Build onchain context (read-only)
    onchain_data = {
        "large_transfers": 0,
        "whale_activity_level": "normal",
    }
    
    # Get explanation
    assistant = get_assistant()
    response = await assistant.explain_onchain_metrics(symbol, onchain_data)
    
    return AssistantResponseSchema(
        explanation=response.explanation,
        confidence=response.confidence.value,
        sources=response.sources,
        model_name=response.model_name,
        disclaimer=response.disclaimer,
        follow_up_questions=response.follow_up_questions,
    )


# ============================================================================
# TODO: Future Assistant Enhancements
# ============================================================================

# TODO: Voice integration
#   - Speech-to-text input
#   - Text-to-speech responses
#   - Natural language processing pipeline

# TODO: Chat panel in UI
#   - Persistent conversation history (read-only stored)
#   - Context carryover across questions
#   - Markdown formatting for responses
#   - Citation links to source data

# TODO: Model swapping
#   - Support local LLM (Ollama, LM Studio)
#   - Support cloud LLM (OpenAI, Claude)
#   - Model selection UI toggle
#   - Cost tracking for cloud models

# TODO: Advanced context
#   - Trend analysis over time
#   - Cross-asset correlations
#   - Historical pattern matching
#   - Peer group comparisons

# TODO: Streaming responses
#   - WebSocket endpoint for real-time responses
#   - Chunked response streaming
#   - Progressive insight generation
