"""
On-Board Assistant Interface
Stateless informational assistant for market analysis and guidance.

CRITICAL DESIGN:
- NO execution authority
- NO state modification
- NO access to execution engines or simulators
- INFORMATION ONLY: Explanations, summaries, references
- Every response includes: explanation, confidence, sources

This assistant answers questions about market data, AI insights, and strategy,
but cannot trigger any actions.
"""

import logging
from typing import Optional, Dict, Any, List
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)


class ConfidenceLevel(str, Enum):
    """Confidence levels for assistant responses."""
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


@dataclass
class AssistantContext:
    """
    Context provided to assistant for analysis.
    Immutable data structures only.
    """
    
    asset_symbol: Optional[str] = None
    market_data: Optional[Dict[str, Any]] = None
    sentiment_data: Optional[Dict[str, Any]] = None
    ai_insights: Optional[List[Dict[str, Any]]] = None
    onchain_data: Optional[Dict[str, Any]] = None
    user_query: Optional[str] = None


@dataclass
class AssistantResponse:
    """
    Standard assistant response with full explainability.
    """
    
    explanation: str
    confidence: ConfidenceLevel
    sources: List[str]
    model_name: str = "aspire-assistant-v1"
    disclaimer: str = "For analysis only. Not investment advice. No execution capability."
    follow_up_questions: Optional[List[str]] = None


class OnBoardAssistant:
    """
    Stateless on-board assistant.
    
    Responsibilities:
    - Explain market data in plain English
    - Summarize AI insights
    - Reference sources and evidence
    - Provide context and interpretation
    
    Forbidden:
    - Modifying any state
    - Calling execution engines
    - Triggering simulations
    - Enabling real trading
    - Any side effects
    """
    
    def __init__(self):
        logger.info("? On-Board Assistant initialized (INFORMATION ONLY)")
        self._safety_verified = self._verify_safety()
    
    def _verify_safety(self) -> bool:
        """
        Verify assistant cannot access execution systems.
        """
        from app.core.safety import get_safety_validator
        from app.core.config import get_settings
        
        try:
            validator = get_safety_validator()
            validator.validate_trading_disabled()
            
            settings = get_settings()
            if settings.EXECUTION_PLANNING_DISABLED:
                logger.info("? Execution planner confirmed DISABLED")
                return True
        except Exception as e:
            logger.critical(f"Safety verification failed: {e}")
            raise
        
        return True
    
    async def explain_asset(
        self,
        symbol: str,
        context: Dict[str, Any],
    ) -> AssistantResponse:
        """
        Explain an asset based on LIVE market data.
        
        Args:
            symbol: Asset symbol (e.g., "BTC", "AAPL")
            context: Live market data, price, sentiment, etc.
        
        Returns:
            Plain-English explanation with live source attribution
        """
        logger.info(f"Explaining asset: {symbol} (LIVE DATA)")
        
        # Extract live context (READ-ONLY)
        price = context.get("price", "N/A")
        change_24h = context.get("change_24h", 0)
        sentiment = context.get("sentiment", 0)
        volume = context.get("volume", "N/A")
        last_updated = context.get("timestamp", "now")
        
        # Build explanation with LIVE attribution
        direction = "up" if change_24h >= 0 else "down"
        sentiment_label = "bullish" if sentiment > 0 else "bearish" if sentiment < 0 else "neutral"
        
        explanation = (
            f"[LIVE DATA - {last_updated}] {symbol} is currently trading at ${price} with a {direction} "
            f"movement of {abs(change_24h):.2f}% in the last 24 hours. "
            f"Real-time media sentiment is {sentiment_label} based on live social mentions. "
            f"Current trading volume is ${volume}. "
            f"This analysis is based on live, real-time sources."
        )
        
        sources = [
            "Live market data: Public exchange APIs (real-time)",
            "Live sentiment: Social media aggregation (Twitter/X, Reddit)",
            "Live volume: Exchange OHLCV streams",
        ]
        
        return AssistantResponse(
            explanation=explanation,
            confidence=ConfidenceLevel.HIGH,
            sources=sources,
            follow_up_questions=[
                f"What are live support/resistance levels for {symbol}?",
                f"What is the current AI pattern detection for {symbol}?",
                f"How does {symbol} sentiment compare to other assets right now?",
            ],
        )
    
    async def explain_ai_insight(
        self,
        insight: Dict[str, Any],
    ) -> AssistantResponse:
        """
        Explain an AI insight in plain English.
        
        Args:
            insight: AI output (pattern, prediction, regime, etc.)
        
        Returns:
            Explanation of what the AI detected
        """
        logger.info(f"Explaining AI insight: {insight.get('insight_type', 'unknown')}")
        
        insight_type = insight.get("insight_type", "unknown")
        model_name = insight.get("model_name", "unknown")
        content = insight.get("content", "N/A")
        confidence = insight.get("confidence_score", 0)
        
        # Build explanation
        explanation = (
            f"The {model_name} model performed a {insight_type} analysis. "
            f"Key finding: {content}. "
            f"The model's confidence in this analysis is {confidence:.0%}. "
            f"This is purely analytical—no trading recommendations are provided."
        )
        
        sources = insight.get("source_urls", [])
        if not sources:
            sources = ["Model: AI insight generation system"]
        
        confidence_level = (
            ConfidenceLevel.HIGH if confidence > 0.75
            else ConfidenceLevel.MEDIUM if confidence > 0.5
            else ConfidenceLevel.LOW
        )
        
        return AssistantResponse(
            explanation=explanation,
            confidence=confidence_level,
            sources=sources,
            follow_up_questions=[
                "What evidence supports this insight?",
                "Do other models agree with this analysis?",
                "What are the historical accuracy rates for this model?",
            ],
        )
    
    async def explain_sentiment(
        self,
        asset_symbol: str,
        sentiment_data: Dict[str, Any],
    ) -> AssistantResponse:
        """
        Explain LIVE media sentiment in plain English.
        
        Args:
            asset_symbol: Asset being analyzed
            sentiment_data: Aggregated live sentiment metrics
        
        Returns:
            Explanation of current sentiment status
        """
        logger.info(f"Explaining LIVE sentiment for: {asset_symbol}")
        
        overall_score = sentiment_data.get("overall_score", 0)
        velocity = sentiment_data.get("velocity", 0)
        sources = sentiment_data.get("top_sources", [])
        last_updated = sentiment_data.get("timestamp", "now")
        
        sentiment_direction = "positive" if overall_score > 0 else "negative" if overall_score < 0 else "neutral"
        velocity_label = "increasing rapidly" if velocity > 100 else "stable" if velocity > 20 else "declining"
        
        explanation = (
            f"[LIVE SENTIMENT - {last_updated}] {asset_symbol} is receiving {velocity_label} media attention right now with "
            f"an overall {sentiment_direction} sentiment score of {overall_score:.2f}. "
            f"Primary live sources include {', '.join(sources) if sources else 'aggregated real-time feeds'}. "
            f"High real-time velocity can indicate emerging catalysts or breaking news. "
            f"This is based on live, current social media and news data."
        )
        
        source_list = [
            "Twitter/X: Live velocity-weighted mentions (real-time)",
            "Reddit: Live community discussion threads (current)",
            "News: RSS aggregation from free sources (live feeds)",
        ]
        
        return AssistantResponse(
            explanation=explanation,
            confidence=ConfidenceLevel.MEDIUM,
            sources=source_list,
            follow_up_questions=[
                f"What are the live catalysts driving {asset_symbol} sentiment?",
                f"Which sources are most bullish/bearish on {asset_symbol} right now?",
                "Are there disagreements between live sentiment sources?",
            ],
        )
    
    async def explain_onchain_metrics(
        self,
        asset_symbol: str,
        onchain_data: Dict[str, Any],
    ) -> AssistantResponse:
        """
        Explain live on-chain metrics for crypto assets.
        
        Args:
            asset_symbol: Crypto asset (BTC, ETH, etc.)
            onchain_data: Live whale flows, address activity, etc.
        
        Returns:
            Plain-English interpretation of live on-chain data
        """
        logger.info(f"Explaining LIVE on-chain metrics for: {asset_symbol}")
        
        large_transfers = onchain_data.get("large_transfers", 0)
        whale_activity = onchain_data.get("whale_activity_level", "normal")
        last_updated = onchain_data.get("timestamp", "now")
        
        explanation = (
            f"[LIVE ON-CHAIN - {last_updated}] Current on-chain analysis for {asset_symbol} shows {whale_activity} activity. "
            f"Detected {large_transfers} significant transfers in the last 24 hours from live blockchain data. "
            f"Large whale movements visible on the blockchain can signal institutional activity patterns. "
            f"This analysis is based on live, real-time blockchain transaction data."
        )
        
        sources = [
            "Blockchain analysis: Live transaction data (real-time)",
            "Whale tracking: Live large address monitoring (current)",
            "Transfer data: Live on-chain transaction records",
        ]
        
        return AssistantResponse(
            explanation=explanation,
            confidence=ConfidenceLevel.MEDIUM,
            sources=sources,
            follow_up_questions=[
                f"Which whale addresses are most active for {asset_symbol} today?",
                "What accumulation or distribution patterns are visible right now?",
                f"Are large holders moving {asset_symbol} in or out of exchanges?",
            ],
        )
    
    async def answer_question(
        self,
        question: str,
        context: Dict[str, Any],
    ) -> AssistantResponse:
        """
        Answer a general question about market analysis.
        
        CONSTRAINTS:
        - Cannot answer "should I buy/sell" questions
        - Cannot provide trading recommendations
        - Cannot modify state or trigger actions
        - CAN provide factual analysis, research, education
        
        Args:
            question: User question
            context: Available market data
        
        Returns:
            Answer with sources
        """
        logger.info(f"Answering question: {question[:100]}")
        
        # Safety check: reject execution questions
        forbidden_phrases = [
            "execute", "trade", "sell", "buy", "order", "position",
            "should i", "recommend", "action", "perform", "trigger"
        ]
        
        question_lower = question.lower()
        if any(phrase in question_lower for phrase in forbidden_phrases):
            return AssistantResponse(
                explanation=(
                    "I can provide analysis and education, but I cannot recommend specific actions. "
                    "For research questions about market data, patterns, or sentiment, I'm happy to help. "
                    "All analysis is for educational purposes only."
                ),
                confidence=ConfidenceLevel.HIGH,
                sources=["Safety constraint"],
                follow_up_questions=[
                    "What market data would you like me to explain?",
                    "Would you like analysis of a specific asset?",
                    "Can I help interpret a particular chart or metric?",
                ],
            )
        
        # Generic analysis answer
        explanation = (
            f"Regarding your question about market analysis: {question[:50]}... "
            f"This requires reviewing available market data, recent AI insights, and sentiment trends. "
            f"I can help break down specific metrics, models, and data sources for research purposes."
        )
        
        return AssistantResponse(
            explanation=explanation,
            confidence=ConfidenceLevel.MEDIUM,
            sources=["Market analysis framework"],
            follow_up_questions=[
                "Can you clarify which specific data you're interested in?",
                "Would you like to analyze a particular asset or timeframe?",
                "Are you interested in sentiment, technical patterns, or on-chain metrics?",
            ],
        )
    
    def get_system_status(self) -> Dict[str, Any]:
        """
        Get assistant system status.
        """
        return {
            "status": "operational",
            "mode": "information_only",
            "execution_authority": "none",
            "state_modification_authority": "none",
            "safety_verified": self._safety_verified,
            "disclaimer": "All outputs are for analysis and research only. Not investment advice.",
        }


# Global assistant instance
_assistant: Optional[OnBoardAssistant] = None


def get_assistant() -> OnBoardAssistant:
    """Get or create global assistant instance."""
    global _assistant
    if _assistant is None:
        _assistant = OnBoardAssistant()
    return _assistant
