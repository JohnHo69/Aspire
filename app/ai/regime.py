"""
Regime Classification Module
Market regime detection (trending, ranging, volatile, etc.)
"""

import logging
from typing import Optional, Dict, Any, List
from enum import Enum

logger = logging.getLogger(__name__)


class MarketRegime(str, Enum):
    """Market regime classifications."""
    
    TRENDING_UP = "trending_up"
    TRENDING_DOWN = "trending_down"
    RANGING = "ranging"
    VOLATILE = "volatile"
    LOW_VOLATILITY = "low_volatility"
    UNKNOWN = "unknown"


class RegimeClassifier:
    """
    Classify market regimes from price history.
    Uses volatility, trend, and momentum indicators.
    """
    
    def __init__(self):
        logger.info("? Regime classifier initialized")
    
    async def classify_regime(
        self,
        asset_symbol: str,
        price_history: List[Dict[str, Any]],
        lookback_periods: int = 90,
    ) -> Dict[str, Any]:
        """
        Classify current market regime.
        
        Args:
            asset_symbol: Asset to analyze
            price_history: OHLCV data
            lookback_periods: Historical period to analyze
        
        Returns:
            Regime classification with confidence
        """
        if not price_history or len(price_history) < lookback_periods:
            logger.warning(f"Insufficient data for regime classification: {asset_symbol}")
            return {
                "regime": MarketRegime.UNKNOWN,
                "confidence": 0.0,
            }
        
        recent_data = price_history[-lookback_periods:]
        
        # Calculate metrics
        volatility = self._calculate_volatility(recent_data)
        trend = self._calculate_trend(recent_data)
        
        # Classify regime
        regime, confidence = self._classify(volatility, trend)
        
        logger.info(f"Regime for {asset_symbol}: {regime} (confidence: {confidence:.0%})")
        
        return {
            "regime": regime.value,
            "confidence": confidence,
            "volatility": volatility,
            "trend": trend,
        }
    
    def _calculate_volatility(self, data: List[Dict[str, Any]]) -> float:
        """
        Calculate price volatility.
        """
        if not data or len(data) < 2:
            return 0.0
        
        closes = [d.get("close", 0) for d in data]
        returns = []
        for i in range(1, len(closes)):
            ret = (closes[i] - closes[i-1]) / closes[i-1]
            returns.append(ret)
        
        if not returns:
            return 0.0
        
        mean_ret = sum(returns) / len(returns)
        variance = sum((r - mean_ret) ** 2 for r in returns) / len(returns)
        std_dev = variance ** 0.5
        
        return std_dev
    
    def _calculate_trend(self, data: List[Dict[str, Any]]) -> float:
        """
        Calculate price trend (-1 to +1).
        """
        if not data or len(data) < 2:
            return 0.0
        
        first_price = data[0].get("close", 0)
        last_price = data[-1].get("close", 0)
        
        if first_price == 0:
            return 0.0
        
        return (last_price - first_price) / first_price
    
    def _classify(self, volatility: float, trend: float) -> tuple[MarketRegime, float]:
        """
        Classify regime based on volatility and trend.
        """
        # Threshold values (tunable)
        HIGH_VOL_THRESHOLD = 0.03
        LOW_VOL_THRESHOLD = 0.01
        TRENDING_THRESHOLD = 0.02
        
        confidence = 0.6  # Base confidence
        
        # High volatility dominates
        if volatility > HIGH_VOL_THRESHOLD:
            return MarketRegime.VOLATILE, confidence
        
        # Low volatility
        if volatility < LOW_VOL_THRESHOLD:
            if abs(trend) > TRENDING_THRESHOLD:
                regime = MarketRegime.TRENDING_UP if trend > 0 else MarketRegime.TRENDING_DOWN
                return regime, confidence
            return MarketRegime.LOW_VOLATILITY, confidence
        
        # Medium volatility
        if abs(trend) > TRENDING_THRESHOLD:
            regime = MarketRegime.TRENDING_UP if trend > 0 else MarketRegime.TRENDING_DOWN
            return regime, confidence
        
        return MarketRegime.RANGING, confidence


# Global instance
_regime_classifier: Optional[RegimeClassifier] = None


def get_regime_classifier() -> RegimeClassifier:
    """Get or create global regime classifier."""
    global _regime_classifier
    if _regime_classifier is None:
        _regime_classifier = RegimeClassifier()
    return _regime_classifier
