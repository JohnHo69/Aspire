"""
Summarization Module
Multi-source synthesis of market data, sentiment, and insights.
"""

import logging
from typing import Optional, Dict, Any, List

logger = logging.getLogger(__name__)


class SummarizationEngine:
    """
    Synthesize multiple data sources into coherent summaries.
    Combines price, sentiment, on-chain, and AI insights.
    """
    
    def __init__(self):
        logger.info("? Summarization engine initialized")
    
    async def summarize_asset(
        self,
        asset_symbol: str,
        price_data: Optional[Dict[str, Any]] = None,
        sentiment_data: Optional[Dict[str, Any]] = None,
        ai_insights: Optional[List[Dict[str, Any]]] = None,
        onchain_data: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Generate comprehensive multi-source summary for an asset.
        
        Args:
            asset_symbol: Asset to summarize
            price_data: Current price and metrics
            sentiment_data: Media sentiment
            ai_insights: AI analysis outputs
            onchain_data: On-chain activity (for crypto)
        
        Returns:
            Comprehensive summary with sources
        """
        logger.info(f"Summarizing {asset_symbol}")
        
        summary = {
            "asset": asset_symbol,
            "price_summary": self._summarize_price(price_data or {}),
            "sentiment_summary": self._summarize_sentiment(sentiment_data or {}),
            "ai_summary": self._summarize_ai(ai_insights or []),
            "onchain_summary": self._summarize_onchain(onchain_data or {}),
            "overall_tone": self._calculate_overall_tone(
                sentiment_data or {},
                ai_insights or [],
            ),
        }
        
        return summary
    
    def _summarize_price(self, price_data: Dict[str, Any]) -> Dict[str, Any]:
        """Summarize price data."""
        return {
            "current": price_data.get("current_price", "N/A"),
            "change_24h": price_data.get("change_24h", 0),
            "volume": price_data.get("volume", 0),
            "market_cap": price_data.get("market_cap", 0),
        }
    
    def _summarize_sentiment(self, sentiment_data: Dict[str, Any]) -> Dict[str, Any]:
        """Summarize sentiment data."""
        return {
            "overall_score": sentiment_data.get("overall_score", 0),
            "velocity": sentiment_data.get("velocity", 0),
            "trending": sentiment_data.get("velocity", 0) > 100,
            "sources": sentiment_data.get("top_sources", []),
        }
    
    def _summarize_ai(self, ai_insights: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Summarize AI insights."""
        if not ai_insights:
            return {"count": 0, "insights": []}
        
        patterns = [i for i in ai_insights if i.get("type") == "pattern"]
        predictions = [i for i in ai_insights if i.get("type") == "prediction"]
        
        return {
            "count": len(ai_insights),
            "patterns_detected": len(patterns),
            "predictions": len(predictions),
            "avg_confidence": sum(i.get("confidence", 0) for i in ai_insights) / len(ai_insights) if ai_insights else 0,
        }
    
    def _summarize_onchain(self, onchain_data: Dict[str, Any]) -> Dict[str, Any]:
        """Summarize on-chain data."""
        return {
            "whale_activity": onchain_data.get("whale_activity_level", "normal"),
            "large_transfers": onchain_data.get("large_transfers", 0),
            "active_addresses": onchain_data.get("active_addresses", 0),
        }
    
    def _calculate_overall_tone(
        self,
        sentiment_data: Dict[str, Any],
        ai_insights: List[Dict[str, Any]],
    ) -> str:
        """
        Calculate overall market tone from all sources.
        """
        sentiment_score = sentiment_data.get("overall_score", 0)
        
        # Count bullish vs bearish insights
        bullish_count = 0
        bearish_count = 0
        for insight in ai_insights:
            content = insight.get("content", "").lower()
            if any(word in content for word in ["up", "bullish", "positive", "strong"]):
                bullish_count += 1
            if any(word in content for word in ["down", "bearish", "negative", "weak"]):
                bearish_count += 1
        
        # Combine signals
        if sentiment_score > 0.3 and bullish_count > bearish_count:
            return "bullish"
        elif sentiment_score < -0.3 and bearish_count > bullish_count:
            return "bearish"
        else:
            return "neutral"


# Global instance
_summarization_engine: Optional[SummarizationEngine] = None


def get_summarization_engine() -> SummarizationEngine:
    """Get or create global summarization engine."""
    global _summarization_engine
    if _summarization_engine is None:
        _summarization_engine = SummarizationEngine()
    return _summarization_engine
