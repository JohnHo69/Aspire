"""
SQLAlchemy ORM Models
Defines database schema for assets, market data, simulations, AI insights, etc.

All tables use async-safe columns.
"""

from datetime import datetime
from sqlalchemy import (
    Column, Integer, String, Float, DateTime, Boolean, Text, JSON,
    ForeignKey, UniqueConstraint, Index, Enum as SQLEnum,
)
from sqlalchemy.orm import declarative_base, relationship
from enum import Enum as PyEnum
import uuid

Base = declarative_base()


# ============================================================================
# ENUMS
# ============================================================================

class AssetClass(str, PyEnum):
    """Asset classification."""
    CRYPTO = "crypto"
    EQUITY = "equity"
    ETF = "etf"
    INDEX = "index"
    COMMODITY = "commodity"
    FX = "fx"


class DataSource(str, PyEnum):
    """Market data source."""
    COINGECKO = "coingecko"
    BINANCE = "binance"
    KRAKEN = "kraken"
    POLYGON = "polygon"
    ALPHA_VANTAGE = "alpha_vantage"


class SentimentSource(str, PyEnum):
    """Media sentiment source."""
    TWITTER = "twitter"
    REDDIT = "reddit"
    NEWS = "news"


# ============================================================================
# ASSET TABLES
# ============================================================================

class Asset(Base):
    """
    Core asset definition.
    Represents a tradeable or analyzable asset (crypto, stock, ETF, etc.).
    """
    __tablename__ = "assets"
    __table_args__ = (
        UniqueConstraint("symbol", "asset_class", name="uq_asset_symbol_class"),
        Index("ix_assets_asset_class", "asset_class"),
    )
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    symbol = Column(String(20), nullable=False)  # e.g., "BTC", "AAPL", "SPY"
    name = Column(String(200), nullable=False)
    asset_class = Column(SQLEnum(AssetClass), nullable=False)
    
    # External identifiers
    coingecko_id = Column(String(100), nullable=True)
    binance_symbol = Column(String(100), nullable=True)
    ticker = Column(String(20), nullable=True)
    
    # Metadata
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    price_data = relationship("PriceData", back_populates="asset", cascade="all, delete-orphan")
    simulations = relationship("SimulationPosition", back_populates="asset")


class PriceData(Base):
    """
    Time-series price data for assets.
    Retained indefinitely per configuration.
    """
    __tablename__ = "price_data"
    __table_args__ = (
        Index("ix_price_data_asset_timestamp", "asset_id", "timestamp"),
        Index("ix_price_data_timestamp", "timestamp"),
    )
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    asset_id = Column(String(36), ForeignKey("assets.id"), nullable=False)
    
    timestamp = Column(DateTime, nullable=False)
    open = Column(Float, nullable=True)
    high = Column(Float, nullable=True)
    low = Column(Float, nullable=True)
    close = Column(Float, nullable=False)
    volume = Column(Float, nullable=True)
    
    source = Column(SQLEnum(DataSource), nullable=False)
    
    # Relationships
    asset = relationship("Asset", back_populates="price_data")


# ============================================================================
# SIMULATION TABLES
# ============================================================================

class SimulationPortfolio(Base):
    """
    Simulated portfolio (paper trading).
    Read-only, never executes real trades.
    """
    __tablename__ = "simulation_portfolios"
    __table_args__ = (
        Index("ix_sim_portfolio_created", "created_at"),
    )
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(200), nullable=False)
    
    initial_capital = Column(Float, nullable=False)
    current_cash = Column(Float, nullable=False)
    
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    positions = relationship("SimulationPosition", back_populates="portfolio", cascade="all, delete-orphan")
    transactions = relationship("SimulationTransaction", back_populates="portfolio", cascade="all, delete-orphan")


class SimulationPosition(Base):
    """
    Simulated position in an asset (paper trading).
    """
    __tablename__ = "simulation_positions"
    __table_args__ = (
        UniqueConstraint("portfolio_id", "asset_id", name="uq_sim_position"),
    )
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    portfolio_id = Column(String(36), ForeignKey("simulation_portfolios.id"), nullable=False)
    asset_id = Column(String(36), ForeignKey("assets.id"), nullable=False)
    
    quantity = Column(Float, nullable=False, default=0.0)
    entry_price = Column(Float, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    portfolio = relationship("SimulationPortfolio", back_populates="positions")
    asset = relationship("Asset", back_populates="simulations")


class SimulationTransaction(Base):
    """
    Simulated buy/sell transaction (audit trail).
    """
    __tablename__ = "simulation_transactions"
    __table_args__ = (
        Index("ix_sim_transaction_portfolio", "portfolio_id"),
        Index("ix_sim_transaction_timestamp", "timestamp"),
    )
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    portfolio_id = Column(String(36), ForeignKey("simulation_portfolios.id"), nullable=False)
    
    order_type = Column(String(10), nullable=False)  # BUY, SELL
    quantity = Column(Float, nullable=False)
    price = Column(Float, nullable=False)
    total_value = Column(Float, nullable=False)
    
    timestamp = Column(DateTime, default=datetime.utcnow)
    notes = Column(Text, nullable=True)
    
    # Relationships
    portfolio = relationship("SimulationPortfolio", back_populates="transactions")


# ============================================================================
# AI INSIGHTS TABLE
# ============================================================================

class AIInsight(Base):
    """
    AI-generated insights with full explainability.
    """
    __tablename__ = "ai_insights"
    __table_args__ = (
        Index("ix_ai_insight_asset", "asset_id"),
        Index("ix_ai_insight_timestamp", "timestamp"),
    )
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    asset_id = Column(String(36), ForeignKey("assets.id"), nullable=False)
    
    insight_type = Column(String(50), nullable=False)  # pattern, prediction, regime, summary
    model_name = Column(String(100), nullable=False)  # Model used
    
    content = Column(Text, nullable=False)
    confidence_score = Column(Float, nullable=False)  # 0.0-1.0
    
    evidence = Column(JSON, nullable=True)  # Raw evidence, sources, etc.
    source_urls = Column(JSON, nullable=True)  # Citations
    
    timestamp = Column(DateTime, default=datetime.utcnow)


# ============================================================================
# MEDIA SENTIMENT TABLE
# ============================================================================

class MediaSentiment(Base):
    """
    Media sentiment data (Twitter, Reddit, news).
    """
    __tablename__ = "media_sentiment"
    __table_args__ = (
        Index("ix_media_asset_source", "asset_id", "source"),
        Index("ix_media_timestamp", "timestamp"),
    )
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    asset_id = Column(String(36), ForeignKey("assets.id"), nullable=False)
    
    source = Column(SQLEnum(SentimentSource), nullable=False)
    
    message = Column(Text, nullable=False)
    sentiment_score = Column(Float, nullable=True)  # -1.0 to 1.0
    velocity = Column(Integer, nullable=False, default=1)  # Mentions in period
    
    url = Column(String(500), nullable=True)  # Original source
    
    timestamp = Column(DateTime, default=datetime.utcnow)


# ============================================================================
# EXECUTION PLANNER TABLE (DISABLED)
# ============================================================================

class ExecutionPlan(Base):
    """
    DISABLED: Execution plans are read-only information structures.
    This table is for research and planning ONLY.
    No mechanism exists to execute these plans.
    """
    __tablename__ = "execution_plans"
    __table_args__ = (
        Index("ix_exec_plan_created", "created_at"),
    )
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    
    strategy_name = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    
    plan_data = Column(JSON, nullable=False)  # Full plan structure
    rationale = Column(Text, nullable=False)  # Why this plan
    
    status = Column(String(20), default="draft")  # draft, reviewed, (NO execution)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    notes = Column(Text, nullable=True)
    
    # SAFETY: No execution timestamp, no status="executed", no bridge to real APIs
