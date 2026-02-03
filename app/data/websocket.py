"""
WebSocket Real-Time Data Streaming
Live market data feeds from exchanges
"""

import asyncio
import logging
import json
from typing import Callable, Optional, Dict, Any
import websockets

logger = logging.getLogger(__name__)


class WebSocketDataStreamManager:
    """
    Manages real-time WebSocket connections to market data providers.
    """
    
    def __init__(self):
        self.connections: Dict[str, Any] = {}
        self.is_running = False
    
    async def connect_binance_stream(
        self,
        symbol: str,
        on_data: Callable,
    ) -> None:
        """
        Connect to Binance WebSocket for real-time price updates.
        
        Args:
            symbol: Trading symbol (e.g., "btcusdt")
            on_data: Callback function for new data
        """
        try:
            stream_name = f"binance_{symbol}"
            url = f"wss://stream.binance.com:9443/ws/{symbol}@aggTrade"
            
            logger.info(f"Connecting to Binance stream: {stream_name}")
            
            async with websockets.connect(url) as websocket:
                self.connections[stream_name] = websocket
                
                while self.is_running:
                    try:
                        message = await websocket.recv()
                        data = json.loads(message)
                        await on_data(data)
                    except asyncio.CancelledError:
                        break
                    except Exception as e:
                        logger.error(f"Error processing Binance data: {e}")
        
        except Exception as e:
            logger.error(f"Binance stream connection failed: {e}")
        finally:
            self.connections.pop(stream_name, None)
    
    async def connect_kraken_stream(
        self,
        product_id: str,
        on_data: Callable,
    ) -> None:
        """
        Connect to Kraken WebSocket for real-time updates.
        """
        try:
            stream_name = f"kraken_{product_id}"
            url = "wss://ws.kraken.com"
            
            logger.info(f"Connecting to Kraken stream: {stream_name}")
            
            async with websockets.connect(url) as websocket:
                self.connections[stream_name] = websocket
                
                # Subscribe to ticker
                subscribe_msg = {
                    "event": "subscribe",
                    "pair": [product_id],
                    "subscription": {"name": "ticker"}
                }
                await websocket.send(json.dumps(subscribe_msg))
                
                while self.is_running:
                    try:
                        message = await websocket.recv()
                        data = json.loads(message)
                        await on_data(data)
                    except asyncio.CancelledError:
                        break
                    except Exception as e:
                        logger.error(f"Error processing Kraken data: {e}")
        
        except Exception as e:
            logger.error(f"Kraken stream connection failed: {e}")
        finally:
            self.connections.pop(stream_name, None)
    
    async def start(self):
        """Start the WebSocket manager."""
        self.is_running = True
        logger.info("WebSocket manager started")
    
    async def stop(self):
        """Stop all WebSocket streams."""
        self.is_running = False
        
        for stream_name, connection in self.connections.items():
            try:
                await connection.close()
            except Exception as e:
                logger.error(f"Error closing {stream_name}: {e}")
        
        self.connections.clear()
        logger.info("WebSocket manager stopped")


# Global manager instance
_ws_manager: Optional[WebSocketDataStreamManager] = None


def get_websocket_manager() -> WebSocketDataStreamManager:
    """Get or create global WebSocket manager."""
    global _ws_manager
    if _ws_manager is None:
        _ws_manager = WebSocketDataStreamManager()
    return _ws_manager
