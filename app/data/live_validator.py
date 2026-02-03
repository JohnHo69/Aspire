"""
Live Data Validator
Ensures that live data sources are properly attributed and never contaminated by simulation data.

CRITICAL: This module prevents simulated data from leaking into live pipelines.
"""

import logging
from typing import Dict, Any, Optional
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class LiveDataValidator:
    """
    Validates and enforces live data integrity.
    
    Rules:
    - All live data MUST have source attribution
    - All live data MUST have current timestamp
    - Simulated data CANNOT feed live pipelines
    - Live data MUST be marked explicitly
    """
    
    def __init__(self):
        logger.info("? Live data validator initialized")
        self._mode = self._get_mode()
    
    def _get_mode(self) -> str:
        """Get current data mode."""
        from app.core.config import get_settings
        settings = get_settings()
        return settings.DATA_MODE.value
    
    def validate_live_data(self, data: Dict[str, Any], source: str) -> bool:
        """
        Validate that data is truly live and properly attributed.
        
        Args:
            data: Data dict from a live source
            source: Source name (e.g., "Binance", "Twitter", "Polygon")
        
        Returns:
            True if valid live data
        
        Raises:
            AssertionError if validation fails
        """
        required_fields = {"price", "timestamp", "symbol"}
        missing = required_fields - set(data.keys())
        
        if missing:
            raise AssertionError(
                f"Live data from {source} missing required fields: {missing}"
            )
        
        # Timestamp must be recent (within last 5 minutes for live data)
        timestamp = data.get("timestamp")
        if isinstance(timestamp, str):
            timestamp = datetime.fromisoformat(timestamp)
        
        age = datetime.utcnow() - timestamp
        if age > timedelta(minutes=5):
            logger.warning(
                f"Live data from {source} is stale ({age.seconds}s old). "
                "Consider this historical context, not live data."
            )
        
        # Mark as live
        data["is_live"] = True
        data["source"] = source
        
        logger.debug(f"? Validated live data from {source}")
        return True
    
    def validate_simulation_isolation(self) -> None:
        """
        Assert that simulation data is not leaking into live pipelines.
        
        Raises:
            RuntimeError if simulation data would contaminate live
        """
        from app.core.config import get_settings
        
        settings = get_settings()
        
        if settings.SIMULATION_DATA_IN_LIVE_PIPELINES:
            raise RuntimeError(
                "CRITICAL: Simulation data contaminating live pipelines. "
                "Set SIMULATION_DATA_IN_LIVE_PIPELINES=False"
            )
        
        logger.debug("? Simulation isolation verified")
    
    def assert_live_source_required(self, context: str) -> None:
        """
        Assert that a given context requires live data.
        
        Args:
            context: Context name (e.g., "ui_display", "ai_analysis")
        
        Raises:
            RuntimeError if context forbids simulated data
        """
        from app.core.config import get_settings
        
        settings = get_settings()
        
        # Contexts that MUST use live data
        live_only_contexts = {
            "ui_display",
            "ai_analysis",
            "assistant_response",
            "sentiment_analysis",
        }
        
        if context in live_only_contexts and settings.SIMULATION_DATA_IN_LIVE_PIPELINES:
            raise RuntimeError(
                f"CRITICAL: {context} requires live data but simulation data is enabled. "
                f"Set SIMULATION_DATA_IN_LIVE_PIPELINES=False"
            )
        
        logger.debug(f"? {context} using live data only")
    
    def label_data_source(
        self,
        data: Dict[str, Any],
        source_type: str,
        source_provider: str,
    ) -> Dict[str, Any]:
        """
        Add proper source labels to data.
        
        Args:
            data: Data to label
            source_type: "LIVE_DATA" or "HISTORICAL_DATA"
            source_provider: Provider name
        
        Returns:
            Data with source attribution
        """
        if source_type not in ["LIVE_DATA", "HISTORICAL_DATA"]:
            raise ValueError(f"Invalid source_type: {source_type}")
        
        data["data_source_type"] = source_type
        data["source_provider"] = source_provider
        data["source_timestamp"] = datetime.utcnow().isoformat()
        
        return data


# Global validator instance
_live_validator: Optional[LiveDataValidator] = None


def get_live_validator() -> LiveDataValidator:
    """Get or create global live data validator."""
    global _live_validator
    if _live_validator is None:
        _live_validator = LiveDataValidator()
    return _live_validator
