"""
Application State Manager
Thread-safe state management for market data, simulations, etc.
"""

import asyncio
from datetime import datetime
from typing import Any, Dict, Optional
import logging

logger = logging.getLogger(__name__)


class AppState:
    """
    Thread-safe application state container.
    Maintains live market data, simulation state, user preferences.
    """
    
    def __init__(self):
        self._lock = asyncio.Lock()
        self._state: Dict[str, Any] = {
            "initialized_at": datetime.utcnow().isoformat(),
            "market_data": {},
            "simulations": {},
            "user_preferences": {},
            "media_sentiment": {},
            "ai_insights": {},
        }
    
    async def get(self, key: str, default: Any = None) -> Any:
        """Get state value (thread-safe)."""
        async with self._lock:
            return self._state.get(key, default)
    
    async def set(self, key: str, value: Any) -> None:
        """Set state value (thread-safe)."""
        async with self._lock:
            self._state[key] = value
            logger.debug(f"State updated: {key}")
    
    async def update(self, updates: Dict[str, Any]) -> None:
        """Batch update state (thread-safe)."""
        async with self._lock:
            self._state.update(updates)
            logger.debug(f"State batch updated: {len(updates)} keys")
    
    async def get_all(self) -> Dict[str, Any]:
        """Get entire state snapshot."""
        async with self._lock:
            return self._state.copy()
    
    async def clear(self) -> None:
        """Clear all state."""
        async with self._lock:
            self._state.clear()
            logger.info("App state cleared")


# Global state instance
_app_state: Optional[AppState] = None


def get_app_state() -> AppState:
    """Get or create global app state."""
    global _app_state
    if _app_state is None:
        _app_state = AppState()
    return _app_state
