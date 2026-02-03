"""
Equities Data Ingestion
Stock, ETF, and index data from Polygon, Alpha Vantage
"""

import asyncio
import logging
from typing import Optional, Dict, Any
import httpx

from app.core.config import get_settings

logger = logging.getLogger(__name__)


class EquitiesDataIngester:
    """
    Fetch equities market data from public APIs.
    Read-only, no trading.
    """
    
    def __init__(self):
        self.settings = get_settings()
        self.client = httpx.AsyncClient(timeout=30)
    
    async def fetch_polygon_stock_ticker(self, ticker: str) -> Optional[Dict[str, Any]]:
        """
        Fetch stock data from Polygon.io
        
        Args:
            ticker: Stock ticker (e.g., "AAPL")
        
        Returns:
            Market data or None
        """
        if not self.settings.POLYGON_API_KEY:
            logger.warning("Polygon API key not configured")
            return None
        
        try:
            url = f"https://api.polygon.io/v1/open-close/{ticker}/{self.get_date()}"
            params = {"apiKey": self.settings.POLYGON_API_KEY}
            
            response = await self.client.get(url, params=params)
            response.raise_for_status()
            return response.json()
        
        except Exception as e:
            logger.error(f"Polygon fetch failed for {ticker}: {e}")
            return None
    
    async def fetch_alpha_vantage_quote(self, ticker: str) -> Optional[Dict[str, Any]]:
        """
        Fetch real-time quote from Alpha Vantage (free tier available)
        
        Args:
            ticker: Stock ticker (e.g., "AAPL")
        
        Returns:
            Quote data or None
        """
        if not self.settings.ALPHA_VANTAGE_API_KEY:
            logger.warning("Alpha Vantage API key not configured")
            return None
        
        try:
            url = "https://www.alphavantage.co/query"
            params = {
                "function": "GLOBAL_QUOTE",
                "symbol": ticker,
                "apikey": self.settings.ALPHA_VANTAGE_API_KEY,
            }
            
            response = await self.client.get(url, params=params)
            response.raise_for_status()
            return response.json()
        
        except Exception as e:
            logger.error(f"Alpha Vantage fetch failed for {ticker}: {e}")
            return None
    
    async def fetch_intraday_data(
        self,
        ticker: str,
        interval: str = "5min",
    ) -> Optional[Dict[str, Any]]:
        """
        Fetch intraday time series data
        """
        if not self.settings.ALPHA_VANTAGE_API_KEY:
            return None
        
        try:
            url = "https://www.alphavantage.co/query"
            params = {
                "function": "TIME_SERIES_INTRADAY",
                "symbol": ticker,
                "interval": interval,
                "apikey": self.settings.ALPHA_VANTAGE_API_KEY,
            }
            
            response = await self.client.get(url, params=params)
            response.raise_for_status()
            return response.json()
        
        except Exception as e:
            logger.error(f"Intraday fetch failed for {ticker}: {e}")
            return None
    
    @staticmethod
    def get_date() -> str:
        """Get today's date in YYYY-MM-DD format"""
        from datetime import date
        return date.today().isoformat()
    
    async def close(self):
        """Close HTTP client."""
        await self.client.aclose()


# Global ingester instance
_equities_ingester: Optional[EquitiesDataIngester] = None


def get_equities_ingester() -> EquitiesDataIngester:
    """Get or create global equities ingester."""
    global _equities_ingester
    if _equities_ingester is None:
        _equities_ingester = EquitiesDataIngester()
    return _equities_ingester
