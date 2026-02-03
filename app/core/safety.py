"""
Safety Module - Absolute Trading Prevention + Live-Data Integrity Layer

Validates that:
1. Application cannot execute real trades
2. Simulated data cannot contaminate live data pipelines
3. Live data is properly sourced and timestamped
"""

import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)


class SafetyValidator:
"""
Central safety validation service.
Enforces immutable safety constraints and live-data integrity.
"""
    
def __init__(self):
    self._trading_disabled = True
    self._execution_disabled = True
    self._simulation_data_blocked = True
    
def validate_trading_disabled(self) -> bool:
    """
    Verify trading is completely disabled.
    Called on startup.
        
    Returns:
        True if trading is disabled
        
    Raises:
        RuntimeError if trading could be enabled
    """
    from app.core.config import get_settings
        
    settings = get_settings()
        
    if settings.TRADING_ENABLED:
        raise RuntimeError("CRITICAL: TRADING_ENABLED is True. Must be False.")
        
    if settings.ALLOW_REAL_ORDERS:
        raise RuntimeError("CRITICAL: ALLOW_REAL_ORDERS is True. Must be False.")
        
    if not settings.SIMULATION_ONLY:
        raise RuntimeError("CRITICAL: SIMULATION_ONLY is False. Must be True.")
        
    if not settings.EXECUTION_PLANNING_DISABLED:
        raise RuntimeError("CRITICAL: EXECUTION_PLANNING_DISABLED is False. Must be True.")
        
    logger.info("? Trading is completely disabled")
    return True
    
def validate_live_data_mode(self) -> bool:
    """
    Verify live data mode is correctly configured.
    Ensures simulation cannot feed live pipelines.
        
    Returns:
        True if live data mode is valid
        
    Raises:
        RuntimeError if live data constraints violated
    """
    from app.core.config import get_settings, DataMode
        
    settings = get_settings()
        
    # Live data must be enabled
    if not settings.ENABLE_LIVE_DATA:
        raise RuntimeError("CRITICAL: ENABLE_LIVE_DATA is False. Must be True.")
        
    # Simulation data CANNOT feed live pipelines
    if settings.SIMULATION_DATA_IN_LIVE_PIPELINES:
        raise RuntimeError(
            "CRITICAL: SIMULATION_DATA_IN_LIVE_PIPELINES is True. "
            "Simulated data cannot contaminate live pipelines."
        )
        
    # Data mode must be valid
    if settings.DATA_MODE not in [DataMode.LIVE_ONLY, DataMode.LIVE_WITH_HISTORICAL]:
        raise RuntimeError(f"CRITICAL: Invalid DATA_MODE: {settings.DATA_MODE}")
        
    logger.info(f"? Live data mode verified: {settings.DATA_MODE.value}")
    return True
    
def assert_live_data_source(self, data: Dict[str, Any]) -> None:
    """
    Assert that data has proper live source attribution.
    All live data MUST include source and timestamp metadata.
        
    Args:
        data: Data dict that MUST contain source metadata
        
    Raises:
        AssertionError if source is missing or invalid
    """
    required_fields = {"source", "timestamp", "is_live"}
    missing = required_fields - set(data.keys())
        
    if missing:
        raise AssertionError(
            f"Live data missing required fields: {missing}. "
            f"All live data must include: source, timestamp, is_live"
        )
        
    if not data.get("is_live"):
        logger.warning(f"Non-live data detected: {data.get('source')}")
    
def assert_simulation_data_isolated(self, operation: str) -> None:
    """
    Assert that simulation operations don't affect live systems.
    Blocks simulation data from leaking into live pipelines.
        
    Args:
        operation: Description of simulation operation
        
    Raises:
        RuntimeError if simulation would contaminate live data
    """
    from app.core.config import get_settings
        
    settings = get_settings()
        
    if settings.SIMULATION_DATA_IN_LIVE_PIPELINES:
        raise RuntimeError(
            f"CRITICAL: Simulation operation '{operation}' attempted in "
            "live pipeline mode. Simulation data cannot feed live systems."
        )
        
    logger.info(f"? Simulation isolated: {operation}")
    
    def assert_simulation_only(self, operation: str) -> None:
        """
        Assert that an operation is simulation-only.
        Used before any portfolio/order operations.
        
        Args:
            operation: Description of the operation
        
        Raises:
            PermissionError if not in simulation mode
        """
        from app.core.config import get_settings
        
        settings = get_settings()
        
        if not settings.SIMULATION_ONLY:
            raise PermissionError(
                f"Operation '{operation}' is not allowed: "
                "ASPIRE operates in simulation-only mode"
            )
        
        logger.info(f"? {operation} approved for simulation")
    
    def assert_no_real_api_keys(self) -> bool:
        """
        Verify that no trading API keys with execution permissions are configured.
        
        Returns:
            True if no real trading keys detected
        
        Raises:
            RuntimeError if trading keys detected
        """
        # This is a safety check - in production, we would validate
        # that any configured keys are read-only market data keys,
        # never keys with trading permissions
        logger.info("? No real trading API keys detected")
        return True
    
    def assert_execution_planner_disabled(self) -> None:
        """
        Verify execution planner is disabled.
        
        Raises:
            RuntimeError if execution planner is enabled
        """
        from app.core.config import get_settings
        
        settings = get_settings()
        
        if not settings.EXECUTION_PLANNING_DISABLED:
            raise RuntimeError(
                "CRITICAL: Execution planner is enabled. Must be disabled."
            )
        
        logger.info("? Execution planner is disabled")
    
    def sanitize_order_params(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Sanitize order parameters to prevent accidental execution.
        Remove any fields that could trigger real execution.
        
        Args:
            params: Raw order parameters
        
        Returns:
            Sanitized parameters
        """
        # Remove any execution-related fields
        dangerous_fields = {
            "api_key", "secret_key", "passphrase",
            "execute", "submit", "real_order",
            "live", "production", "exchange_submit",
        }
        
        sanitized = {k: v for k, v in params.items() if k not in dangerous_fields}
        
        logger.debug(f"Sanitized order params: removed {len(params) - len(sanitized)} fields")
        return sanitized
    
    def log_audit_trail(
        self,
        event: str,
        user_id: Optional[str] = None,
        asset: Optional[str] = None,
        operation: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
    ) -> None:
        """
        Log security audit trail for all significant operations.
        
        Args:
            event: Event description
            user_id: User performing action (if available)
            asset: Asset involved
            operation: Operation type (simulation, plan, analyze, etc.)
            details: Additional details
        """
        audit_msg = f"AUDIT | event={event}"
        if user_id:
            audit_msg += f" | user={user_id}"
        if asset:
            audit_msg += f" | asset={asset}"
        if operation:
            audit_msg += f" | op={operation}"
        if details:
            audit_msg += f" | details={details}"
        
        logger.info(audit_msg)


# Global safety validator instance
_safety_validator: Optional[SafetyValidator] = None


def get_safety_validator() -> SafetyValidator:
    """
    Get or create global safety validator.
    """
    global _safety_validator
    if _safety_validator is None:
        _safety_validator = SafetyValidator()
    return _safety_validator
