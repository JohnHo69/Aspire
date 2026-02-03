"""
Core Configuration Module
Loads environment variables and validates settings.
LIVE-first, safety-first architecture.
"""

from functools import lru_cache
from typing import Optional
from pydantic_settings import BaseSettings
from pathlib import Path
from enum import Enum


class DataMode(str, Enum):
    """
    Data mode determines how ASPIRE sources and processes market data.
    """
    LIVE_ONLY = "live_only"  # Real-time data only
    LIVE_WITH_HISTORICAL = "live_with_historical"  # Live + historical context


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables and .env file.
    
    Safety-first: Defaults disable execution capabilities.
    LIVE-first: Real-time market and media data.
    """
    
    # ========================================================================
    # DATA MODE (CRITICAL)
    # ========================================================================
    
    DATA_MODE: DataMode = DataMode.LIVE_ONLY
    """
    Controls data sourcing:
    - LIVE_ONLY: Only real-time, current market/media data (default)
    - LIVE_WITH_HISTORICAL: Live + historical context for analysis
    
    Simulation data CANNOT feed live pipelines regardless of mode.
    """
    
    # ========================================================================
    # SERVER & ENVIRONMENT
    # ========================================================================
    
    ENVIRONMENT: str = "development"
    DEBUG: bool = True
    SERVER_HOST: str = "127.0.0.1"
    SERVER_PORT: int = 8000
    
    # ========================================================================
    # DATABASE (PostgreSQL + SQLAlchemy Async)
    # ========================================================================
    
    DATABASE_URL: str = "postgresql+asyncpg://aspire:aspire@localhost:5432/aspire"
    DATABASE_POOL_SIZE: int = 20
    DATABASE_MAX_OVERFLOW: int = 10
    DATABASE_POOL_RECYCLE: int = 3600
    DATABASE_ECHO: bool = False  # Set to True for SQL logging
    
    # ========================================================================
    # LOGGING
    # ========================================================================
    
    LOG_LEVEL: str = "INFO"
    LOG_FILE: Optional[str] = None  # None = console only
    
    # ========================================================================
    # SAFETY CONSTRAINTS (ABSOLUTE)
    # ========================================================================
    
    # TRADING MUST ALWAYS BE DISABLED
    TRADING_ENABLED: bool = False  # HARDCODED OFF
    SIMULATION_ONLY: bool = True
    EXECUTION_PLANNING_DISABLED: bool = True
    ALLOW_REAL_ORDERS: bool = False  # HARDCODED OFF
    
    # ========================================================================
    # API KEYS (Market Data - NO TRADING KEYS)
    # ========================================================================
    
    # Crypto data (read-only)
    COINGECKO_API_KEY: Optional[str] = None  # Free API, no key needed
    BINANCE_API_KEY: Optional[str] = None  # Read-only public data only
    KRAKEN_API_KEY: Optional[str] = None  # Read-only public data only
    
    # Equities data (read-only)
    POLYGON_API_KEY: Optional[str] = None  # Stock/options data
    ALPHA_VANTAGE_API_KEY: Optional[str] = None  # Stock data
    
    # Media & sentiment (read-only)
    TWITTER_BEARER_TOKEN: Optional[str] = None  # Read-only
    REDDIT_CLIENT_ID: Optional[str] = None
    REDDIT_CLIENT_SECRET: Optional[str] = None
    
    # ========================================================================
    # DATA SOURCING (LIVE-FIRST)
    # ========================================================================
    
    ENABLE_LIVE_DATA: bool = True  # Always enabled (cannot be disabled)
    ENABLE_WEBSOCKETS: bool = True
    ENABLE_HISTORICAL_CONTEXT: bool = True  # For analysis context only
    
    # Simulation is optional, never default
    ENABLE_SIMULATION: bool = False  # Can be enabled for testing only
    SIMULATION_DATA_IN_LIVE_PIPELINES: bool = False  # STRICT: Cannot be True
    
    # ========================================================================
    # FEATURES (Development Control)
    # ========================================================================
    
    ENABLE_AI_INSIGHTS: bool = True
    EXECUTION_PLANNER_DISABLED: bool = True  # Always False for safety
    
    # ========================================================================
    # AI MODELS (Local or Cloud)
    # ========================================================================
    
    AI_PROVIDER: str = "local"  # "local" or "openai"
    OPENAI_API_KEY: Optional[str] = None
    OPENAI_MODEL: str = "gpt-4"
    USE_LOCAL_LLM: bool = True  # Use local models when available
    
    # ========================================================================
    # DATA LIMITS
    # ========================================================================
    
    MAX_ASSETS_PER_CLASS: int = 100
    CRYPTO_ASSETS_LIMIT: int = 100
    EQUITIES_ASSETS_LIMIT: int = 100
    HISTORICAL_DATA_RETENTION_DAYS: int = 365  # Store 1 year of history
    
    # ========================================================================
    # WORKER POOL & ASYNC
    # ========================================================================
    
    MAX_CONCURRENT_REQUESTS: int = 100
    REQUEST_TIMEOUT_SECONDS: int = 30
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """
    Cached settings instance.
    Loaded once on startup.
    """
    return Settings()


def validate_safety_settings():
"""
Explicit safety validation.
Called on startup to ensure no trading is possible and data mode is correct.
"""
settings = get_settings()
    
violations = []
    
# SAFETY: Trading must be disabled
if settings.TRADING_ENABLED:
    violations.append("TRADING_ENABLED is True - must be False")
    
if not settings.SIMULATION_ONLY:
    violations.append("SIMULATION_ONLY is False - must be True")
    
if not settings.EXECUTION_PLANNING_DISABLED:
    violations.append("EXECUTION_PLANNING_DISABLED is False - must be True")
    
if settings.ALLOW_REAL_ORDERS:
    violations.append("ALLOW_REAL_ORDERS is True - must be False")
    
# LIVE-FIRST: Simulation data cannot feed live pipelines
if settings.SIMULATION_DATA_IN_LIVE_PIPELINES:
    violations.append(
        "SIMULATION_DATA_IN_LIVE_PIPELINES is True - "
        "Simulation cannot feed live pipelines"
    )
    
# LIVE: Live data must be enabled
if not settings.ENABLE_LIVE_DATA:
    violations.append("ENABLE_LIVE_DATA is False - must be True")
    
# DATA_MODE validation
if settings.DATA_MODE not in [DataMode.LIVE_ONLY, DataMode.LIVE_WITH_HISTORICAL]:
    violations.append(f"Invalid DATA_MODE: {settings.DATA_MODE}")
    
if violations:
    raise RuntimeError(
        f"Safety constraint violations detected:\n" + "\n".join(violations)
    )


if __name__ == "__main__":
    settings = get_settings()
    print("Configuration loaded:")
    print(f"  Environment: {settings.ENVIRONMENT}")
    print(f"  Debug: {settings.DEBUG}")
    print(f"  Database: {settings.DATABASE_URL}")
    print(f"  Trading Enabled: {settings.TRADING_ENABLED}")
    print(f"  Simulation Only: {settings.SIMULATION_ONLY}")
    validate_safety_settings()
    print("? All safety constraints validated")
