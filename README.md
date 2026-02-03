"""
ASPIRE - Windows Desktop Market Intelligence Platform

Version: 0.1.0
Author: Mateo Martinez
Date: 01-02-2026

================================
PROJECT OVERVIEW
================================

ASPIRE is a Windows-only, local-first desktop market intelligence platform
inspired by Kraken's UI/UX design. It provides cross-asset market data analysis,
media sentiment tracking, AI-driven insights, and simulation-only execution planning.

**CRITICAL: This application NEVER places real trades.**

================================
ARCHITECTURE
================================

Backend:
- FastAPI async web server (Python 3.11)
- PostgreSQL database with async SQLAlchemy
- Market data ingestion from public APIs
- AI orchestrator with explainability layer
- Simulation engine (paper trading only)

Frontend:
- React + TypeScript with TailwindCSS
- Tauri desktop shell (Rust wrapper)
- TradingView Lightweight Charts integration
- Dark mode, analyst-focused UI

Desktop:
- Tauri framework (Rust shell only, logic in Python/TS)
- Windows OS only
- Local-first architecture

================================
TECH STACK
================================

Python Backend:
- FastAPI (async, WebSockets)
- SQLAlchemy 2.0 async
- PostgreSQL + asyncpg
- httpx (async HTTP client)
- Pydantic (data validation)

Frontend:
- React 18
- TypeScript 5
- TailwindCSS 3
- Framer Motion (animations)
- Zustand (state management)

Desktop:
- Tauri 1.x (Rust framework)
- Windows 10+

================================
GETTING STARTED
================================

1. Backend Setup
   cd aspire/
   python -m venv venv
   source venv/Scripts/activate  # Windows
   pip install -r requirements.txt
   
   Setup PostgreSQL database:
   createdb aspire
   
   Start backend:
   python app/main.py

2. Frontend Setup
   cd frontend/
   npm install
   npm run dev
   
   For Tauri build:
   npm run tauri:dev

3. Database Initialization
   python -m alembic upgrade head

================================
FOLDER STRUCTURE
================================

aspire/
??? app/
?   ??? main.py                 # FastAPI bootstrap
?   ??? api/                    # API endpoints
?   ?   ??? router.py
?   ?   ??? health.py
?   ?   ??? assets.py
?   ?   ??? media.py
?   ?   ??? ai.py
?   ?   ??? simulation.py
?   ??? core/                   # Core application
?   ?   ??? config.py           # Settings & configuration
?   ?   ??? logging.py          # Structured logging
?   ?   ??? state.py            # App state management
?   ?   ??? safety.py           # Safety constraints
?   ??? data/                   # Market data ingestion
?   ?   ??? crypto.py           # Crypto data
?   ?   ??? equities.py         # Stock data
?   ?   ??? onchain.py          # On-chain metrics
?   ?   ??? websocket.py        # Real-time streams
?   ??? media/                  # Media sentiment
?   ?   ??? twitter.py
?   ?   ??? reddit.py
?   ?   ??? news.py
?   ??? ai/                     # AI insights
?   ?   ??? orchestrator.py     # Central AI coordinator
?   ?   ??? summarization.py
?   ?   ??? pattern.py
?   ?   ??? regime.py
?   ?   ??? evidence.py
?   ??? simulation/             # Paper trading
?   ?   ??? engine.py           # Simulation engine
?   ?   ??? portfolio.py
?   ??? execution/              # DISABLED (safety)
?   ?   ??? planner.py
?   ?   ??? DISABLED.txt
?   ??? db/                     # Database
?       ??? models.py           # SQLAlchemy ORM
?       ??? session.py          # Async session management
?       ??? migrations/
??? frontend/
?   ??? src/
?   ?   ??? app.tsx             # Main component
?   ?   ??? main.tsx            # Entry point
?   ?   ??? layouts/            # Layout components
?   ?   ??? pages/              # Page components
?   ?   ??? components/         # Reusable components
?   ?   ??? store/              # Zustand store
?   ?   ??? styles/             # CSS/Tailwind
?   ??? tauri.conf.json         # Tauri config
?   ??? package.json
??? config/
?   ??? app.yaml                # Application config
?   ??? ai.yaml                 # AI models config
??? tests/                      # Unit tests
?   ??? api/
?   ??? ai/
?   ??? data/
??? .env                        # Environment variables
??? README.md

================================
SAFETY CONSTRAINTS (NON-NEGOTIABLE)
================================

1. Trading Disabled
   - TRADING_ENABLED = False (hardcoded)
   - No real exchange API keys with trading permissions
   - Execution layer is DISABLED
   - All operations are simulation-only

2. Data Ingestion Safe
   - Read-only public API keys only
   - No authentication for sensitive operations
   - No bridge to real markets

3. Simulation Only
   - All trades are in-memory simulations
   - Portfolio calculations are hypothetical
   - Full audit trail of all operations
   - Results are for research only

4. AI Safety
   - All AI outputs include confidence scores
   - Model names and sources are explicit
   - Disagreements between models are shown
   - NO execution recommendations provided

5. Execution Planner Disabled
   - Exists only for research/planning
   - Cannot execute any real trades
   - Raises error if accessed
   - No connection to real exchanges

================================
DATABASE SCHEMA
================================

Tables:
- assets                   # Crypto, stocks, ETFs, commodities
- price_data              # Historical OHLCV time series
- simulation_portfolios   # Paper trading portfolios
- simulation_positions    # Paper positions
- simulation_transactions # Audit trail of simulated trades
- ai_insights            # AI analysis with explainability
- media_sentiment        # Twitter, Reddit, news sentiment
- execution_plans        # (DISABLED) Research only

================================
FEATURES
================================

? Market Data
  - Real-time WebSocket feeds (Binance, Kraken)
  - Historical data retention (365 days)
  - Crypto, equities, ETFs, commodities, FX
  - On-chain metrics (whale flows, transfers)

? Media & Sentiment
  - Twitter/X monitoring (velocity-weighted)
  - Reddit analysis (subreddit trust tiers)
  - RSS news feeds (free sources only)
  - Media heatmap visualization

? AI Insights (Information Only)
  - Pattern detection (technical analysis)
  - Price forecasting (30-day predictions)
  - Market regime classification
  - Multi-source summarization
  - Model comparison & disagreement detection

? Simulation
  - Paper trading portfolios
  - BUY/SELL simulation
  - Portfolio performance tracking
  - Transaction history & audit trail

? User Interface
  - Dark mode (default)
  - Kraken-like sidebar navigation
  - Information-dense layout
  - Apple-like polish with Framer Motion

================================
API ENDPOINTS
================================

Health:
  GET /api/health

Assets:
  GET /api/assets/list
  GET /api/assets/{symbol}
  GET /api/assets/{symbol}/price-history

Simulation:
  POST /api/simulation/portfolio (create)
  GET /api/simulation/portfolio/{id}
  POST /api/simulation/trade (simulate)
  GET /api/simulation/portfolio/{id}/positions

AI Insights:
  POST /api/ai/analyze (request analysis)
  GET /api/ai/insights/{symbol}
  GET /api/ai/compare-models/{symbol}

Media:
  GET /api/media/sentiment/{symbol}
  GET /api/media/heatmap
  GET /api/media/summary/{symbol}

================================
CONFIGURATION
================================

Environment variables (.env):
- SERVER_HOST, SERVER_PORT
- DATABASE_URL
- TRADING_ENABLED (False - hardcoded)
- API keys for data sources (read-only only)
- Feature flags (all safe)

YAML Config (config/app.yaml):
- Server, database, safety settings
- Data source configuration
- AI model selection
- Data retention policies

================================
RUNNING TESTS
================================

Unit tests (pytest):
  cd tests/
  pytest -v

Backend:
  python -m pytest tests/api/ -v
  python -m pytest tests/ai/ -v
  python -m pytest tests/data/ -v

Frontend (Vitest):
  npm run test

================================
DEPLOYMENT
================================

Windows Desktop App:
  1. Setup Python 3.11 & PostgreSQL locally
  2. Configure .env with API keys (read-only)
  3. Build Tauri app: npm run tauri:build
  4. Distribute .msi installer

Cloud Deployment (NOT Recommended):
  - This is a local-first app
  - Deploy backend to cloud if needed
  - Frontend remains desktop-only
  - PostgreSQL can be local or managed service

================================
PERFORMANCE TARGETS
================================

- API response time: <100ms
- WebSocket latency: <50ms
- AI insights generation: <5 seconds
- UI frame rate: 60 FPS
- Memory footprint: <500MB

================================
SUPPORT & DOCUMENTATION
================================

API Documentation: http://localhost:8000/api/docs
Architecture Decisions: See ADR/ directory
Contributing Guidelines: CONTRIBUTING.md

================================
LICENSE & AUTHORS
================================

Project: ASPIRE
Author: Mateo Martinez
Date: 01-02-2026
Status: Alpha v0.1.0

Local-first, simulation-only market intelligence platform.
NO REAL TRADES POSSIBLE.
"""
