"""
Simulation Engine
Pure portfolio simulation (paper trading) - no real execution capability
"""

import logging
from typing import Dict, List, Any, Optional
from datetime import datetime
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)


@dataclass
class SimulationTransaction:
    """A simulated trade."""
    
    order_type: str  # BUY or SELL
    asset_symbol: str
    quantity: float
    price: float
    timestamp: datetime = field(default_factory=datetime.utcnow)
    
    @property
    def total_value(self) -> float:
        return self.quantity * self.price


@dataclass
class SimulationPosition:
    """Current position in an asset."""
    
    asset_symbol: str
    quantity: float
    entry_price: float
    entry_time: datetime = field(default_factory=datetime.utcnow)
    
    @property
    def notional_value(self) -> float:
        return self.quantity * self.entry_price


class SimulationPortfolio:
    """
    Simulation portfolio for paper trading.
    Read-only, never executes real trades.
    """
    
    def __init__(
        self,
        portfolio_id: str,
        name: str,
        initial_capital: float,
    ):
        self.portfolio_id = portfolio_id
        self.name = name
        self.initial_capital = initial_capital
        self.cash = initial_capital
        
        self.positions: Dict[str, SimulationPosition] = {}
        self.transactions: List[SimulationTransaction] = []
        self.created_at = datetime.utcnow()
    
    def simulate_buy(
        self,
        asset_symbol: str,
        quantity: float,
        price: float,
    ) -> Dict[str, Any]:
        """
        Simulate a buy order (paper trading only).
        
        Args:
            asset_symbol: Asset to buy
            quantity: Number of units
            price: Price per unit
        
        Returns:
            Transaction result
        """
        total_cost = quantity * price
        
        # Validate cash
        if total_cost > self.cash:
            return {
                "status": "rejected",
                "reason": "insufficient_cash",
                "required": total_cost,
                "available": self.cash,
            }
        
        # Deduct cash
        self.cash -= total_cost
        
        # Update or create position
        if asset_symbol in self.positions:
            existing = self.positions[asset_symbol]
            # Average down/up
            total_quantity = existing.quantity + quantity
            weighted_price = (existing.quantity * existing.entry_price + total_cost) / total_quantity
            existing.quantity = total_quantity
            existing.entry_price = weighted_price
        else:
            self.positions[asset_symbol] = SimulationPosition(
                asset_symbol=asset_symbol,
                quantity=quantity,
                entry_price=price,
            )
        
        # Record transaction
        transaction = SimulationTransaction(
            order_type="BUY",
            asset_symbol=asset_symbol,
            quantity=quantity,
            price=price,
        )
        self.transactions.append(transaction)
        
        logger.info(f"Simulated BUY: {quantity} {asset_symbol} @ {price} = {total_cost}")
        
        return {
            "status": "simulated",
            "order_type": "BUY",
            "asset": asset_symbol,
            "quantity": quantity,
            "price": price,
            "total_cost": total_cost,
            "cash_remaining": self.cash,
        }
    
    def simulate_sell(
        self,
        asset_symbol: str,
        quantity: float,
        price: float,
    ) -> Dict[str, Any]:
        """
        Simulate a sell order (paper trading only).
        
        Args:
            asset_symbol: Asset to sell
            quantity: Number of units
            price: Price per unit
        
        Returns:
            Transaction result
        """
        # Validate position
        if asset_symbol not in self.positions:
            return {
                "status": "rejected",
                "reason": "no_position",
            }
        
        position = self.positions[asset_symbol]
        
        if quantity > position.quantity:
            return {
                "status": "rejected",
                "reason": "insufficient_position",
                "required": quantity,
                "available": position.quantity,
            }
        
        # Calculate proceeds
        proceeds = quantity * price
        
        # Update cash
        self.cash += proceeds
        
        # Update position
        position.quantity -= quantity
        if position.quantity == 0:
            del self.positions[asset_symbol]
        
        # Record transaction
        transaction = SimulationTransaction(
            order_type="SELL",
            asset_symbol=asset_symbol,
            quantity=quantity,
            price=price,
        )
        self.transactions.append(transaction)
        
        logger.info(f"Simulated SELL: {quantity} {asset_symbol} @ {price} = {proceeds}")
        
        return {
            "status": "simulated",
            "order_type": "SELL",
            "asset": asset_symbol,
            "quantity": quantity,
            "price": price,
            "proceeds": proceeds,
            "cash_remaining": self.cash,
        }
    
    def get_portfolio_value(self, current_prices: Dict[str, float]) -> Dict[str, Any]:
        """
        Calculate total portfolio value at current prices.
        
        Args:
            current_prices: Dict of {symbol: price}
        
        Returns:
            Portfolio metrics
        """
        positions_value = 0.0
        position_details = []
        
        for symbol, position in self.positions.items():
            current_price = current_prices.get(symbol, position.entry_price)
            position_value = position.quantity * current_price
            unrealized_pnl = position_value - (position.quantity * position.entry_price)
            
            positions_value += position_value
            
            position_details.append({
                "asset": symbol,
                "quantity": position.quantity,
                "entry_price": position.entry_price,
                "current_price": current_price,
                "position_value": position_value,
                "unrealized_pnl": unrealized_pnl,
                "return_pct": (unrealized_pnl / (position.quantity * position.entry_price)) * 100,
            })
        
        total_value = self.cash + positions_value
        total_return = total_value - self.initial_capital
        total_return_pct = (total_return / self.initial_capital) * 100
        
        return {
            "portfolio_id": self.portfolio_id,
            "total_value": total_value,
            "cash": self.cash,
            "positions_value": positions_value,
            "initial_capital": self.initial_capital,
            "total_return": total_return,
            "total_return_pct": total_return_pct,
            "positions": position_details,
            "transaction_count": len(self.transactions),
        }
    
    def get_transaction_history(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Get recent transactions."""
        return [
            {
                "order_type": t.order_type,
                "asset": t.asset_symbol,
                "quantity": t.quantity,
                "price": t.price,
                "value": t.total_value,
                "timestamp": t.timestamp.isoformat(),
            }
            for t in self.transactions[-limit:]
        ]


class SimulationEngine:
    """
    Central simulation engine.
    Manages multiple simulation portfolios.
    NEVER executes real trades.
    """
    
    def __init__(self):
        self.portfolios: Dict[str, SimulationPortfolio] = {}
    
    def create_portfolio(
        self,
        portfolio_id: str,
        name: str,
        initial_capital: float,
    ) -> SimulationPortfolio:
        """Create a new simulation portfolio."""
        portfolio = SimulationPortfolio(portfolio_id, name, initial_capital)
        self.portfolios[portfolio_id] = portfolio
        logger.info(f"Created simulation portfolio: {name} ({initial_capital})")
        return portfolio
    
    def get_portfolio(self, portfolio_id: str) -> Optional[SimulationPortfolio]:
        """Get a simulation portfolio."""
        return self.portfolios.get(portfolio_id)
    
    def list_portfolios(self) -> List[SimulationPortfolio]:
        """List all simulation portfolios."""
        return list(self.portfolios.values())


# Global simulation engine instance
_simulation_engine: Optional[SimulationEngine] = None


def get_simulation_engine() -> SimulationEngine:
    """Get or create global simulation engine."""
    global _simulation_engine
    if _simulation_engine is None:
        _simulation_engine = SimulationEngine()
    return _simulation_engine
