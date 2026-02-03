"""
Simulation Endpoints
Paper trading / portfolio simulation (read-only, safe)
NO REAL EXECUTION
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel

from app.db.session import get_db_session
from app.db.models import SimulationPortfolio, SimulationPosition, SimulationTransaction, Asset
from app.core.safety import get_safety_validator

router = APIRouter()


# ============================================================================
# SCHEMAS
# ============================================================================

class SimulationPortfolioSchema(BaseModel):
    id: str
    name: str
    initial_capital: float
    current_cash: float
    total_value: float
    is_active: bool


class SimulationPositionSchema(BaseModel):
    asset_symbol: str
    quantity: float
    entry_price: Optional[float]
    current_price: Optional[float]
    position_value: Optional[float]


class CreateSimulationPortfolioRequest(BaseModel):
    name: str
    initial_capital: float


class SimulateTradeRequest(BaseModel):
    """SIMULATION ONLY - no real execution"""
    portfolio_id: str
    asset_symbol: str
    order_type: str  # BUY or SELL
    quantity: float
    price: float


# ============================================================================
# ENDPOINTS
# ============================================================================

@router.post("/portfolio")
async def create_simulation_portfolio(
    request: CreateSimulationPortfolioRequest,
    db: AsyncSession = Depends(get_db_session),
) -> SimulationPortfolioSchema:
    """
    Create a new simulation portfolio.
    
    SIMULATION ONLY - No real money, no real execution.
    """
    safety = get_safety_validator()
    safety.assert_simulation_only("create_simulation_portfolio")
    safety.log_audit_trail(
        event="create_simulation_portfolio",
        operation="portfolio_creation",
        details={"name": request.name, "capital": request.initial_capital},
    )
    
    portfolio = SimulationPortfolio(
        name=request.name,
        initial_capital=request.initial_capital,
        current_cash=request.initial_capital,
    )
    
    db.add(portfolio)
    await db.commit()
    await db.refresh(portfolio)
    
    return SimulationPortfolioSchema(
        id=portfolio.id,
        name=portfolio.name,
        initial_capital=portfolio.initial_capital,
        current_cash=portfolio.current_cash,
        total_value=portfolio.current_cash,  # No positions yet
        is_active=portfolio.is_active,
    )


@router.get("/portfolio/{portfolio_id}")
async def get_simulation_portfolio(
    portfolio_id: str,
    db: AsyncSession = Depends(get_db_session),
) -> SimulationPortfolioSchema:
    """
    Get simulation portfolio details.
    """
    query = select(SimulationPortfolio).where(SimulationPortfolio.id == portfolio_id).limit(1)
    result = await db.execute(query)
    portfolio = result.scalar_one_or_none()
    
    if not portfolio:
        raise HTTPException(status_code=404, detail="Portfolio not found")
    
    # Calculate positions value (stubbed - would sum position values)
    positions_value = 0.0  # TODO: Calculate from positions
    total_value = portfolio.current_cash + positions_value
    
    return SimulationPortfolioSchema(
        id=portfolio.id,
        name=portfolio.name,
        initial_capital=portfolio.initial_capital,
        current_cash=portfolio.current_cash,
        total_value=total_value,
        is_active=portfolio.is_active,
    )


@router.post("/trade")
async def simulate_trade(
    request: SimulateTradeRequest,
    db: AsyncSession = Depends(get_db_session),
) -> dict:
    """
    Simulate a buy/sell trade.
    
    SIMULATION ONLY - No real execution.
    - Validates order parameters
    - Checks portfolio cash
    - Records transaction (audit trail only)
    - Updates position
    """
    safety = get_safety_validator()
    safety.assert_simulation_only("simulate_trade")
    
    # Validate portfolio exists
    portfolio_query = select(SimulationPortfolio).where(
        SimulationPortfolio.id == request.portfolio_id
    ).limit(1)
    portfolio_result = await db.execute(portfolio_query)
    portfolio = portfolio_result.scalar_one_or_none()
    
    if not portfolio:
        raise HTTPException(status_code=404, detail="Portfolio not found")
    
    # Validate asset exists
    asset_query = select(Asset).where(Asset.symbol == request.asset_symbol.upper()).limit(1)
    asset_result = await db.execute(asset_query)
    asset = asset_result.scalar_one_or_none()
    
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")
    
    # Calculate trade value
    order_type = request.order_type.upper()
    if order_type not in ["BUY", "SELL"]:
        raise HTTPException(status_code=400, detail="Invalid order type (BUY or SELL)")
    
    trade_value = request.quantity * request.price
    
    # Validate cash for buy orders
    if order_type == "BUY" and trade_value > portfolio.current_cash:
        raise HTTPException(status_code=400, detail="Insufficient cash")
    
    # Record transaction (audit trail)
    transaction = SimulationTransaction(
        portfolio_id=portfolio.id,
        order_type=order_type,
        quantity=request.quantity,
        price=request.price,
        total_value=trade_value,
        notes=f"Simulated {order_type} of {request.quantity} {request.asset_symbol} @ {request.price}",
    )
    
    db.add(transaction)
    
    # Update portfolio cash
    if order_type == "BUY":
        portfolio.current_cash -= trade_value
    else:
        portfolio.current_cash += trade_value
    
    await db.commit()
    
    safety.log_audit_trail(
        event="simulate_trade",
        operation=f"{order_type.lower()}_simulation",
        asset=request.asset_symbol,
        details={
            "quantity": request.quantity,
            "price": request.price,
            "total": trade_value,
        },
    )
    
    return {
        "status": "simulated",
        "order_type": order_type,
        "asset": request.asset_symbol,
        "quantity": request.quantity,
        "price": request.price,
        "total_value": trade_value,
        "portfolio_cash_remaining": portfolio.current_cash,
    }


@router.get("/portfolio/{portfolio_id}/positions")
async def get_simulation_positions(
    portfolio_id: str,
    db: AsyncSession = Depends(get_db_session),
) -> List[SimulationPositionSchema]:
    """
    Get all positions in a simulation portfolio.
    """
    query = (
        select(SimulationPosition)
        .where(SimulationPosition.portfolio_id == portfolio_id)
        .where(SimulationPosition.quantity > 0)
    )
    result = await db.execute(query)
    positions = result.scalars().all()
    
    return [
        SimulationPositionSchema(
            asset_symbol=p.asset.symbol,
            quantity=p.quantity,
            entry_price=p.entry_price,
            current_price=None,  # TODO: Fetch current price
            position_value=None,
        )
        for p in positions
    ]
