"""
AI Orchestrator
Central coordination of all AI insights with explainability layer.
Routes to pattern detection, prediction, summarization, regime classification.

CRITICAL: All outputs explicitly labeled as LIVE_DATA or HISTORICAL_DATA.
Simulation outputs never feed live AI pipelines.
"""

import logging
from typing import Dict, Any, Optional, List
from datetime import datetime
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class AIOutput:
    """
    Standard AI output format with full explainability and data source attribution.
    
    CRITICAL: All outputs must specify data_source_type to ensure live vs simulated data
    integrity is maintained.
    """
    
    insight_type: str  # pattern, prediction, regime, summary
    model_name: str
    content: str
    confidence_score: float  # 0.0-1.0
    evidence: Dict[str, Any]  # Raw evidence
    source_urls: List[str]
    data_source_type: str  # "LIVE_DATA" or "HISTORICAL_DATA" (REQUIRED)
    timestamp: Optional[datetime] = None
    disagreements: Optional[List[Dict[str, Any]]] = None


class AIOrchestrator:
    """
    Coordinates AI insights across multiple models.
    Enforces explainability: confidence, model name, sources, evidence.
    NEVER provides execution recommendations.
    """
    
    def __init__(self):
        self.available_models = [
            "aspire-pattern-v1",
            "aspire-prediction-v1",
            "aspire-regime-v1",
            "aspire-summary-v1",
        ]
    
    async def analyze_pattern(
        self,
        asset_symbol: str,
        price_history: List[Dict[str, Any]],
    ) -> AIOutput:
        """
        Detect technical patterns in price history.
        
        Args:
            asset_symbol: Asset to analyze
            price_history: List of OHLCV data
        
        Returns:
            AI output with live/historical source attribution
        """
        logger.info(f"Analyzing patterns for {asset_symbol}")
        
        # Stub: Real implementation would run pattern recognition models
        
        return AIOutput(
            insight_type="pattern",
            model_name="aspire-pattern-v1",
            content="[Pattern analysis pending implementation]",
            confidence_score=0.0,
            evidence={
                "patterns_found": [],
                "price_levels": {},
            },
            source_urls=[],
            data_source_type="LIVE_DATA",  # CRITICAL: Label data source
            timestamp=datetime.utcnow(),
        )
    
    async def forecast_price(
        self,
        asset_symbol: str,
        lookback_periods: int = 90,
        forecast_periods: int = 30,
    ) -> AIOutput:
        """
        Generate price forecast with uncertainty bounds.
        
        Args:
            asset_symbol: Asset to forecast
            lookback_periods: Historical data for training
            forecast_periods: Periods to forecast ahead
        
        Returns:
            Forecast with confidence score and data source attribution
        """
        logger.info(f"Forecasting {asset_symbol} ({forecast_periods} periods ahead)")
        
        # Stub: Real implementation would use ARIMA, LSTM, or ensemble
        
        return AIOutput(
            insight_type="prediction",
            model_name="aspire-prediction-v1",
            content="[Price forecast pending implementation]",
            confidence_score=0.0,
            evidence={
                "forecast_values": [],
                "uncertainty_bounds": {"lower": [], "upper": []},
                "model_inputs": {},
            },
            source_urls=[],
            data_source_type="LIVE_DATA",  # CRITICAL: Label data source
            timestamp=datetime.utcnow(),
        )
    
    async def classify_regime(
        self,
        asset_symbol: str,
        lookback_periods: int = 90,
    ) -> AIOutput:
        """
        Classify current market regime (trending, ranging, volatile, etc.)
        
        Args:
            asset_symbol: Asset to analyze
            lookback_periods: Historical data for classification
        
        Returns:
            Regime classification with evidence and data source attribution
        """
        logger.info(f"Classifying regime for {asset_symbol}")
        
        # Stub: Real implementation would use Hidden Markov Models, clustering, etc.
        
        return AIOutput(
            insight_type="regime",
            model_name="aspire-regime-v1",
            content="[Regime classification pending implementation]",
            confidence_score=0.0,
            evidence={
                "regime": "",
                "transitions": [],
                "probabilities": {},
            },
            source_urls=[],
            data_source_type="LIVE_DATA",  # CRITICAL: Label data source
            timestamp=datetime.utcnow(),
        )
    
    async def summarize_insights(
        self,
        asset_symbol: str,
        include_sentiment: bool = True,
        include_onchain: bool = True,
    ) -> AIOutput:
        """
        Summarize all available information about an asset.
        Combines live price, sentiment, on-chain, and other signals.
        
        Args:
            asset_symbol: Asset to summarize
            include_sentiment: Include live media sentiment
            include_onchain: Include on-chain data
        
        Returns:
            Multi-source summary with data source attribution
        """
        logger.info(f"Summarizing insights for {asset_symbol}")
        
        # Stub: Real implementation would aggregate all live data sources
        
        return AIOutput(
            insight_type="summary",
            model_name="aspire-summary-v1",
            content="[Multi-source summary pending implementation]",
            confidence_score=0.0,
            evidence={
                "sources_used": [],
                "key_metrics": {},
                "highlights": [],
            },
            source_urls=[],
            data_source_type="LIVE_DATA",  # CRITICAL: Label data source
            timestamp=datetime.utcnow(),
        )
    
    async def compare_models(
        self,
        asset_symbol: str,
        insight_type: str,
    ) -> Dict[str, Any]:
        """
        Run multiple models and compare predictions.
        Show disagreements explicitly.
        
        Args:
            asset_symbol: Asset to analyze
            insight_type: Type of insight to generate
        
        Returns:
            Comparison of model outputs
        """
        logger.info(f"Comparing models for {asset_symbol} - {insight_type}")
        
        # Stub: Run multiple models and aggregate
        
        return {
            "asset": asset_symbol,
            "insight_type": insight_type,
            "models": {},
            "disagreement_index": 0.0,
            "recommendation": "Review disagreements before using insights",
        }
    
    def validate_safety(self, output: AIOutput) -> bool:
        """
        Validate AI output for safety and integrity.
        
        Checks:
        - Must include confidence score
        - Must include model name
        - Must NOT recommend trading
        - Must include data source type
        - Must NOT suggest execution
        """
        if not output.confidence_score or output.confidence_score < 0 or output.confidence_score > 1:
            logger.warning(f"Invalid confidence score: {output.confidence_score}")
            return False
        
        if not output.model_name:
            logger.warning("Missing model name")
            return False
        
        if not output.data_source_type or output.data_source_type not in ["LIVE_DATA", "HISTORICAL_DATA"]:
            logger.warning(f"Invalid data_source_type: {output.data_source_type}")
            return False
        
        # Critical: No trading recommendations
        dangerous_phrases = ["execute", "buy", "sell", "order", "trade"]
        content_lower = output.content.lower()
        if any(phrase in content_lower for phrase in dangerous_phrases):
            logger.warning("AI output contains trading recommendations - BLOCKED")
            return False
        
        return True


# Global orchestrator instance
_orchestrator: Optional[AIOrchestrator] = None


def get_ai_orchestrator() -> AIOrchestrator:
    """Get or create global AI orchestrator."""
    global _orchestrator
    if _orchestrator is None:
        _orchestrator = AIOrchestrator()
    return _orchestrator
