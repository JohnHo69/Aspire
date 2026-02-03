"""
ASPIRE Application Package
"""

__version__ = "0.1.0"
__author__ = "Mateo Martinez"
__description__ = "Windows Desktop Market Intelligence Platform"

import logging

# Configure root logger
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(name)s | %(levelname)s | %(message)s',
)

logger = logging.getLogger(__name__)
logger.info(f"ASPIRE v{__version__} - Market Intelligence Platform")
logger.info("??  SIMULATION ONLY - NO REAL TRADES")
