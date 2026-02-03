"""
Crypto Data Ingestion
Real-time and historical data from CoinGecko, Binance, Kraken
"""

import asyncio
import logging
from typing import Optional, Dict, Any
from datetime import datetime
import httpx

from app.core.config import get_settings

logger = logging.getLogger(__name__)


class CryptoDataIngester:
    """
    Fetch crypto market data from public APIs.
    Read-only, no trading.
    """
    
    def __init__(self):
        self.settings = get_settings()
        self.client = httpx.AsyncClient(timeout=30)
    
    async def fetch_coingecko_data(self, crypto_id: str) -> Optional[Dict[str, Any]]:
        """
        Fetch data from CoinGecko (free, no API key needed).
        
        Args:
            crypto_id: CoinGecko crypto ID (e.g., "bitcoin")
        
        Returns:
            Market data dict or None
        """
        try:
            url = f"https://api.coingecko.com/api/v3/simple/price"
            params = {
                "ids": crypto_id,
                "vs_currencies": "usd",
                "include_market_cap": "true",
                "include_24hr_vol": "true",
            }
            
            response = await self.client.get(url, params=params)
            response.raise_for_status()
            return response.json()
        
        except Exception as e:
            logger.error(f"CoinGecko fetch failed for {crypto_id}: {e}")
            return None
    
    async def fetch_binance_klines(
        self,
        symbol: str,
        interval: str = "1h",
        limit: int = 100,
    ) -> Optional[list]:
        """
        Fetch historical klines (OHLCV) from Binance.
        
        Args:
            symbol: Trading pair (e.g., "BTCUSD")
            interval: Kline interval (1m, 5m, 1h, 1d, etc.)
            limit: Number of klines
        
        Returns:
            List of OHLCV data or None
        """
        try:
            url = "https://api.binance.com/api/v3/klines"
            params = {
                "symbol": symbol,
                "interval": interval,
                "limit": limit,
            }
            
            response = await self.client.get(url, params=params)
            response.raise_for_status()
            return response.json()
        
        except Exception as e:
            logger.error(f"Binance klines fetch failed for {symbol}: {e}")
            return None
    
    async def fetch_kraken_ticker(self, pair: str) -> Optional[Dict[str, Any]]:
        """
        Fetch ticker data from Kraken (public endpoint).
        
        Args:
            pair: Asset pair (e.g., "XXBTZUSD")
        
        Returns:
            Ticker data or None
        """
        try:
            url = "https://api.kraken.com/0/public/Ticker"
            params = {"pair": pair}
            
            response = await self.client.get(url, params=params)
            response.raise_for_status()
            data = response.json()
            
            if data.get("error"):
                logger.warning(f"Kraken error: {data['error']}")
                return None
            
            return data.get("result")
        
        except Exception as e:
            logger.error(f"Kraken ticker fetch failed for {pair}: {e}")
            return None
    
    async def close(self):
        """Close HTTP client."""
        await self.client.aclose()


# Global ingester instance
_crypto_ingester: Optional[CryptoDataIngester] = None


def get_crypto_ingester() -> CryptoDataIngester:
    """Get or create global crypto ingester."""
    global _crypto_ingester
    if _crypto_ingester is None:
        _crypto_ingester = CryptoDataIngester()
    return _crypto_ingester
