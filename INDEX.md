================================================================================
ASPIRE PROJECT INDEX
================================================================================

Welcome to ASPIRE - Windows Desktop Market Intelligence Platform v0.1.0

This index helps you navigate the project structure and documentation.

================================================================================
QUICK REFERENCE
================================================================================

START HERE:
  1. README.md                - Project overview & features
  2. BOOTSTRAP.md             - Setup & quick-start guide  
  3. ARCHITECTURE.md          - Technical architecture
  4. BOOTSTRAP_COMPLETE.md    - Completion summary

RUNNING THE APP:
  Backend:  python app/main.py
  Frontend: npm run dev (from frontend/)
  DB:       PostgreSQL (createdb aspire)

API DOCS:
  Swagger:  http://localhost:8000/api/docs
  ReDoc:    http://localhost:8000/api/redoc

================================================================================
DIRECTORY STRUCTURE
================================================================================

aspire/
??? app/                           # Python FastAPI backend
?   ??? main.py                    # Application entry point
?   ??? core/                      # Core services
?   ?   ??? config.py              # Configuration & settings
?   ?   ??? logging.py             # Structured logging
?   ?   ??? safety.py              # Safety constraints & validation
?   ?   ??? state.py               # Application state management
?   ??? api/                       # REST API endpoints
?   ?   ??? router.py              # Main router
?   ?   ??? health.py              # Health check
?   ?   ??? assets.py              # Market data endpoints
?   ?   ??? ai.py                  # AI insights endpoints
?   ?   ??? simulation.py          # Simulation endpoints
?   ?   ??? media.py               # Sentiment endpoints
?   ?   ??? assistant.py           # ON-BOARD ASSISTANT (NEW)
?   ??? data/                      # Market data ingestion (READ-ONLY)
?   ?   ??? crypto.py              # Crypto data sources
?   ?   ??? equities.py            # Stock data sources
?   ?   ??? onchain.py             # Blockchain metrics
?   ?   ??? websocket.py           # Real-time streams
?   ??? ai/                        # AI insights & analysis
?   ?   ??? orchestrator.py        # Central AI coordinator
?   ?   ??? assistant.py           # Stateless assistant interface
?   ?   ??? pattern.py             # Pattern detection
?   ?   ??? regime.py              # Market regime classification
?   ?   ??? summarization.py       # Multi-source synthesis
?   ?   ??? evidence.py            # Evidence tracking
?   ??? simulation/                # Portfolio simulation (PURE - NO EXECUTION)
?   ?   ??? engine.py              # Simulation engine
?   ?   ??? portfolio.py           # Simulation portfolio (stub)
?   ??? execution/                 # Execution layer (DISABLED FOR SAFETY)
?   ?   ??? planner.py             # Disabled execution planner
?   ?   ??? DISABLED.txt           # Safety notice
?   ??? db/                        # Database layer
?       ??? session.py             # Async session management
?       ??? models.py              # SQLAlchemy ORM schema
?       ??? migrations/            # Alembic migrations
?
??? frontend/                      # React + TypeScript frontend
?   ??? src/
?   ?   ??? app.tsx                # Main app component
?   ?   ??? main.tsx               # Entry point
?   ?   ??? layouts/
?   ?   ?   ??? MainLayout.tsx     # Main layout
?   ?   ??? pages/
?   ?   ?   ??? MarketOverview.tsx
?   ?   ?   ??? MediaHeatmap.tsx
?   ?   ?   ??? AIInsights.tsx
?   ?   ?   ??? AssetDetail.tsx
?   ?   ?   ??? SimulationDashboard.tsx
?   ?   ??? components/
?   ?   ?   ??? Sidebar.tsx        # Navigation sidebar
?   ?   ??? store/
?   ?   ?   ??? app.ts             # Zustand state store
?   ?   ??? styles/
?   ?       ??? globals.css        # TailwindCSS setup
?   ??? package.json               # npm dependencies
?   ??? tauri.conf.json            # Tauri desktop config
?
??? config/                        # Configuration files
?   ??? app.yaml                   # Application configuration
?
??? tests/                         # Test suite
?   ??? bootstrap_safety_test.py   # Safety verification tests
?
??? .env                           # Environment variables (defaults set)
??? requirements.txt               # Python dependencies
??? README.md                      # Full project documentation
??? BOOTSTRAP.md                   # Quick-start guide
??? BOOTSTRAP_COMPLETE.md          # Completion summary
??? ARCHITECTURE.md                # Technical architecture
??? INDEX.md                       # This file

================================================================================
KEY FILES BY PURPOSE
================================================================================

GETTING STARTED:
  README.md          ? What is ASPIRE?
  BOOTSTRAP.md       ? How to set up & run
  ARCHITECTURE.md    ? How does it work?

CONFIGURATION:
  .env               ? Environment variables
  config/app.yaml    ? YAML configuration
  requirements.txt   ? Python dependencies

SAFETY & VERIFICATION:
  app/core/safety.py                    ? Safety constraints
  app/core/config.py                    ? Configuration validation
  tests/bootstrap_safety_test.py        ? Safety tests
  app/execution/DISABLED.txt            ? Execution disabled notice

ON-BOARD ASSISTANT (NEW):
  app/ai/assistant.py                   ? Core assistant logic
  app/api/assistant.py                  ? API endpoints
  Tests in bootstrap_safety_test.py

DATA INGESTION:
  app/data/crypto.py        ? Crypto sources
  app/data/equities.py      ? Stock sources
  app/data/onchain.py       ? On-chain metrics
  app/data/websocket.py     ? Real-time streams

AI SYSTEM:
  app/ai/orchestrator.py    ? Central coordinator
  app/ai/pattern.py         ? Pattern detection
  app/ai/regime.py          ? Regime classification
  app/ai/summarization.py   ? Multi-source summary
  app/ai/evidence.py        ? Evidence tracking

SIMULATION:
  app/simulation/engine.py  ? Pure simulation engine
  app/api/simulation.py     ? Simulation endpoints

FRONTEND:
  frontend/src/app.tsx                ? Main app
  frontend/src/layouts/MainLayout.tsx ? Layout
  frontend/src/pages/*                ? Page components
  frontend/src/store/app.ts           ? State management

API ROUTES:
  app/api/router.py         ? Main router
  app/api/health.py         ? Health checks
  app/api/assets.py         ? Asset data
  app/api/ai.py             ? AI insights
  app/api/simulation.py     ? Simulation
  app/api/media.py          ? Sentiment
  app/api/assistant.py      ? Assistant endpoints

DATABASE:
  app/db/models.py          ? ORM schema (17 tables)
  app/db/session.py         ? Async session management

================================================================================
CORE CONCEPTS
================================================================================

SIMULATION-ONLY:
  - Application CANNOT place real trades
  - All trades are in-memory simulations
  - Simulation engine is pure (no side effects)
  - Transaction history stored for audit trail
  - Implementation: app/simulation/engine.py

SAFETY-FIRST:
  - Trading disabled (hardcoded, cannot be changed)
  - Execution planner disabled (raises RuntimeError)
  - All data ingestion is read-only
  - No real API keys with trading permissions
  - Full audit logging of all operations
  - Implementation: app/core/safety.py

ON-BOARD ASSISTANT (NEW):
  - Stateless informational interface
  - Zero execution authority
  - Every response includes: explanation, confidence, sources
  - Cannot trigger actions or modify state
  - Rejects trade recommendation requests
  - Implementation: app/ai/assistant.py + app/api/assistant.py

EXPLAINABILITY:
  - All AI outputs include confidence scores
  - Model names are explicit
  - Sources are cited
  - Evidence is tracked
  - Disagreements are shown
  - Implementation: app/ai/evidence.py

LOCAL-FIRST:
  - PostgreSQL runs locally
  - All computation local
  - No cloud dependencies required
  - Can operate fully offline (except market data APIs)
  - Windows desktop only

================================================================================
API ENDPOINT REFERENCE
================================================================================

HEALTH & STATUS:
  GET /api/health                  ? System health check
  GET /api/assistant/status        ? Assistant status

MARKET DATA:
  GET /api/assets/list             ? List assets
  GET /api/assets/{symbol}         ? Asset details
  GET /api/assets/{symbol}/price-history ? Historical prices

AI INSIGHTS:
  POST /api/ai/analyze             ? Request analysis
  GET /api/ai/insights/{symbol}    ? Get insights
  GET /api/ai/compare-models/{symbol} ? Compare models

MEDIA & SENTIMENT:
  GET /api/media/sentiment/{symbol}    ? Asset sentiment
  GET /api/media/heatmap               ? Media heatmap
  GET /api/media/summary/{symbol}      ? Sentiment summary

SIMULATION:
  POST /api/simulation/portfolio        ? Create portfolio
  GET /api/simulation/portfolio/{id}    ? Get portfolio
  POST /api/simulation/trade            ? Simulate trade
  GET /api/simulation/portfolio/{id}/positions ? Get positions

ASSISTANT (NEW):
  GET /api/assistant/status              ? Assistant status
  POST /api/assistant/explain/asset      ? Explain asset
  POST /api/assistant/explain/insight    ? Explain insight
  POST /api/assistant/explain/sentiment  ? Explain sentiment
  GET /api/assistant/onchain/{symbol}    ? On-chain explanation
  POST /api/assistant/question           ? Answer question

DOCUMENTATION:
  GET /api/docs                    ? Swagger UI
  GET /api/redoc                   ? ReDoc
  GET /api/openapi.json            ? OpenAPI spec

================================================================================
DEVELOPMENT WORKFLOW
================================================================================

1. SETUP:
   $ python -m venv venv
   $ venv\\Scripts\\activate
   $ pip install -r requirements.txt
   $ createdb aspire
   $ python app/main.py

2. FRONTEND (new terminal):
   $ cd frontend
   $ npm install
   $ npm run dev

3. VERIFY:
   $ pytest tests/bootstrap_safety_test.py

4. EXPLORE:
   - Frontend: http://localhost:5173
   - API Docs: http://localhost:8000/api/docs
   - Assistant: POST to /api/assistant/explain/asset

5. MODIFY:
   - Backend files auto-reload (uvicorn --reload)
   - Frontend files auto-reload (vite)
   - Tests: pytest tests/

================================================================================
SAFETY CHECKLIST (BEFORE USE)
================================================================================

Configuration:
  ? TRADING_ENABLED = False
  ? SIMULATION_ONLY = True
  ? EXECUTION_PLANNING_DISABLED = True
  ? ALLOW_REAL_ORDERS = False

Testing:
  ? pytest tests/bootstrap_safety_test.py PASSES
  ? All tests show green checks

Database:
  ? PostgreSQL running
  ? Database "aspire" created
  ? All 17 tables created

Backend:
  ? No startup errors
  ? Health check returns OK
  ? Assistant initializes

Frontend:
  ? Loads on localhost:5173
  ? Can communicate with backend

Safety:
  ? Assistant status shows "execution_authority": "none"
  ? Execution planner raises RuntimeError
  ? No real trading possible

? All items checked ? Ready to use!

================================================================================
COMMON TASKS
================================================================================

Add a new API endpoint:
  1. Create function in app/api/{module}.py
  2. Add to router in app/api/router.py
  3. Test with pytest
  4. Document in docstring

Add a new AI model:
  1. Create file in app/ai/
  2. Implement in orchestrator.py
  3. Add endpoint in app/api/ai.py
  4. Include confidence & sources
  5. Test explainability

Add market data source:
  1. Create fetcher in app/data/
  2. Verify read-only (no trading capability)
  3. Add error handling
  4. Integration test
  5. Document in config

Modify database schema:
  1. Update app/db/models.py
  2. Create Alembic migration: alembic revision --autogenerate -m "desc"
  3. Apply: alembic upgrade head
  4. Test with new schema

Deploy desktop app:
  1. npm run build (frontend)
  2. npm run tauri:build (creates .msi)
  3. Distribute .msi to users
  4. Users run installer on Windows

================================================================================
TROUBLESHOOTING
================================================================================

Backend won't start:
  ? Check PostgreSQL is running
  ? Verify .env DATABASE_URL
  ? Check port 8000 not in use
  ? Run: python app/main.py (verbose output)

Frontend won't connect to backend:
  ? Check backend is running on localhost:8000
  ? Check CORS is configured
  ? Browser DevTools ? Network tab ? check requests
  ? Verify http://localhost:8000/api/health works

Database connection failed:
  ? psql -U aspire -d aspire (test connection)
  ? Check PostgreSQL service running
  ? Verify credentials in .env

Safety tests fail:
  ? DO NOT modify safety constraints
  ? Check app/core/config.py hasn't been edited
  ? Verify .env TRADING_ENABLED=False
  ? Contact: This indicates a serious issue

Assistant not responding:
  ? Check /api/assistant/status endpoint
  ? Verify backend logs for errors
  ? Check database connection
  ? Restart backend

See BOOTSTRAP.md for more troubleshooting.

================================================================================
SUPPORT & DOCUMENTATION
================================================================================

Core Documentation:
  README.md          - Project overview
  BOOTSTRAP.md       - Setup guide
  ARCHITECTURE.md    - Technical design
  This file (INDEX.md) - Navigation

API Documentation:
  http://localhost:8000/api/docs (Swagger)
  http://localhost:8000/api/redoc (ReDoc)

Code Documentation:
  All Python files have detailed docstrings
  TypeScript files have JSDoc comments
  See specific files for implementation details

Contact:
  Author: Mateo Martinez
  Created: 01-02-2026
  Status: Alpha v0.1.0

================================================================================
PROJECT COMPLETE ?
================================================================================

ASPIRE is ready for development and testing.

Key Points:
  ? NO REAL TRADING POSSIBLE
  ? SIMULATION ONLY
  ? ON-BOARD ASSISTANT INCLUDED
  ? FULL EXPLAINABILITY
  ? PRODUCTION-GRADE SAFETY

Start with README.md or BOOTSTRAP.md.

Enjoy ASPIRE!
================================================================================
"""
