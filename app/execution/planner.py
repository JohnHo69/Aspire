"""
EXECUTION PLANNER - DISABLED

This module is intentionally DISABLED. No execution capability exists.

The execution planner module is designed for research and analysis purposes only:
- Analyze potential execution strategies
- Plan hypothetical trades
- Test execution logic in simulation

CRITICAL SAFETY CONSTRAINTS:
- No real API keys can be used
- No orders are submitted
- No external execution possible
- Read-only information structures only
- Full audit logging of all operations

This module serves as a research and planning tool, not a trading system.
"""

import logging

logger = logging.getLogger(__name__)


class ExecutionPlannerDisabled:
    """
    Execution planner is DISABLED by design.
    This is a placeholder to prevent accidental usage.
    """
    
    def __init__(self):
        logger.critical("??  EXECUTION PLANNER IS DISABLED")
        logger.critical("This application is SIMULATION ONLY")
        logger.critical("No real trades can be executed")
    
    def __getattr__(self, name):
        """Intercept any method call to the disabled planner."""
        raise RuntimeError(
            "EXECUTION PLANNER IS DISABLED. "
            "ASPIRE operates in simulation mode only. "
            "No real trades can be executed."
        )


# Global instance - raises error if accessed
_planner = ExecutionPlannerDisabled()


def get_execution_planner():
    """
    Attempting to get the execution planner will raise an error.
    This is intentional for safety.
    """
    raise RuntimeError(
        "EXECUTION PLANNER IS DISABLED. "
        "ASPIRE is a market intelligence and simulation platform, not a trading system."
    )
