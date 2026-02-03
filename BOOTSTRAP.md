"""
ASPIRE BOOTSTRAP GUIDE
Quick-start for local development setup
"""

# ============================================================================
# PREREQUISITE CHECKS
# ============================================================================

PRE_REQUISITES = {
    "Python": "3.11+",
    "PostgreSQL": "14+",
    "Node.js": "18+ (for frontend)",
    "Git": "Latest",
    "OS": "Windows 10+ only",
}

# ============================================================================
# STEP 1: ENVIRONMENT SETUP
# ============================================================================

STEP_1_COMMANDS = """
# Clone or navigate to repository
cd aspire/

# Create Python virtual environment
python -m venv venv

# Activate venv (Windows)
venv\\Scripts\\activate

# Upgrade pip
python -m pip install --upgrade pip

# Install Python dependencies
pip install -r requirements.txt

# Verify installation
pip list | findstr fastapi sqlalchemy
"""

# ============================================================================
# STEP 2: DATABASE SETUP
# ============================================================================

STEP_2_COMMANDS = """
# Create PostgreSQL database
# Run as PostgreSQL user or admin:

createdb aspire
createuser aspire --password
# When prompted, enter password: aspire

# Grant privileges
psql -U postgres -d aspire -c "GRANT ALL PRIVILEGES ON DATABASE aspire TO aspire;"

# Verify connection
psql -U aspire -d aspire -c "SELECT 1"
# Should output: 1
"""

# ============================================================================
# STEP 3: APPLICATION CONFIGURATION
# ============================================================================

STEP_3_SETUP = """
# .env file is already created with defaults
# Review .env to ensure settings:

# Server
SERVER_HOST=127.0.0.1
SERVER_PORT=8000

# Database
DATABASE_URL=postgresql+asyncpg://aspire:aspire@localhost:5432/aspire

# Safety (VERIFY THESE ARE SET)
TRADING_ENABLED=False          # ? MUST BE False
SIMULATION_ONLY=True           # ? MUST BE True
EXECUTION_PLANNING_DISABLED=True  # ? MUST BE True
ALLOW_REAL_ORDERS=False        # ? MUST BE False

# Optional: Add API keys for data sources (read-only only)
# COINGECKO_API_KEY=
# POLYGON_API_KEY=
# etc.
"""

# ============================================================================
# STEP 4: DATABASE MIGRATIONS
# ============================================================================

STEP_4_COMMANDS = """
# Initialize Alembic (if needed)
alembic init alembic

# Create initial migration
alembic revision --autogenerate -m "Initial schema"

# Apply migrations
alembic upgrade head

# Verify tables created
psql -U aspire -d aspire -c "\\dt"
# Should show: assets, price_data, simulation_portfolios, etc.
"""

# ============================================================================
# STEP 5: START BACKEND
# ============================================================================

STEP_5_STARTUP = """
# From aspire/ directory with venv activated:
python app/main.py

# Expected output:
# ================================================================================
# ASPIRE STARTUP
# ================================================================================
# Environment: development
# Debug: True
# Database: postgresql+asyncpg://aspire:aspire@localhost:5432/aspire
# Windows OS: True
# ? Safety constraints validated
# ? Database initialized
# ? On-Board Assistant initialized (INFORMATION ONLY)
#
# INFO:     Started server process [PID]
# INFO:     Uvicorn running on http://127.0.0.1:8000

# Backend is now running!
# API docs: http://localhost:8000/api/docs
"""

# ============================================================================
# STEP 6: START FRONTEND (NEW TERMINAL)
# ============================================================================

STEP_6_FRONTEND = """
# From a NEW terminal (keep backend running):
cd frontend/

# Install dependencies
npm install

# Start dev server
npm run dev

# Expected output:
# ?  Local:   http://localhost:5173/
# ?  press h + enter to show help

# Frontend is now running!
# Navigate to http://localhost:5173
"""

# ============================================================================
# STEP 7: VERIFY SYSTEM
# ============================================================================

STEP_7_VERIFICATION = """
# Test health endpoint
curl http://localhost:8000/api/health

# Expected response:
{
  "status": "ok",
  "service": "ASPIRE",
  "database": "healthy",
  "version": "0.1.0",
  "safety": {
    "trading_enabled": false,
    "simulation_only": true,
    "execution_planning_disabled": true
  }
}

# Test assistant endpoint
curl -X POST http://localhost:8000/api/assistant/status

# Expected response:
{
  "status": "operational",
  "mode": "information_only",
  "execution_authority": "none",
  "state_modification_authority": "none",
  "safety_verified": true,
  "disclaimer": "All outputs are for analysis and research only..."
}
"""

# ============================================================================
# STEP 8: RUN TESTS
# ============================================================================

STEP_8_TESTS = """
# Run safety tests (with venv activated)
pytest tests/bootstrap_safety_test.py -v

# Run all tests
pytest tests/ -v --cov=app

# Expected: All safety tests PASS
"""

# ============================================================================
# STEP 9: BUILD TAURI APP (Optional)
# ============================================================================

STEP_9_TAURI = """
# Desktop app build (requires Rust installed)
cd frontend/

# Install Tauri CLI
npm install --save-dev @tauri-apps/cli

# Development
npm run tauri:dev

# Production build
npm run tauri:build

# Output: dist/aspire_0.1.0_x64_en-US.msi
"""

# ============================================================================
# TROUBLESHOOTING
# ============================================================================

TROUBLESHOOTING = """
DATABASE CONNECTION FAILED:
  - Check PostgreSQL is running
  - Verify DATABASE_URL in .env
  - Test: psql -U aspire -d aspire -c "SELECT 1"
  
CORS ERRORS:
  - Backend and frontend running on localhost
  - Check frontend is on http://localhost:5173
  - Check backend is on http://localhost:8000
  
SAFETY CONSTRAINTS VIOLATION:
  - Do NOT modify config.py safety defaults
  - Do NOT set TRADING_ENABLED=True
  - Do NOT disable EXECUTION_PLANNING_DISABLED
  - These are hardcoded for safety
  
API AUTHENTICATION ERRORS:
  - Ensure only read-only public API keys are configured
  - Never use trading keys or private keys
  - Keys are optional; app works with public data only
"""

# ============================================================================
# QUICK REFERENCE
# ============================================================================

QUICK_START = """
# Full setup in one go (Windows PowerShell):

# 1. Python backend
python -m venv venv
.\\venv\\Scripts\\Activate.ps1
pip install -r requirements.txt

# 2. Database (from psql)
createdb aspire
createuser aspire --password

# 3. Start backend
python app/main.py

# 4. Frontend (new terminal)
cd frontend
npm install
npm run dev

# Done! Visit http://localhost:5173
"""

# ============================================================================
# SAFETY CHECKLIST
# ============================================================================

SAFETY_CHECKLIST = """
Before running production or sharing with others:

? TRADING_ENABLED=False in .env
? SIMULATION_ONLY=True in .env
? EXECUTION_PLANNING_DISABLED=True in .env
? ALLOW_REAL_ORDERS=False in .env
? No real exchange API keys with trading permissions
? All API keys are read-only public data keys
? Safety tests pass: pytest tests/bootstrap_safety_test.py
? Assistant status shows: "execution_authority": "none"
? Execution planner raises RuntimeError when accessed
? Database initialized with correct schema
? Backend health check returns all green

? All checks pass ? Ready for use
? Any check fails ? DO NOT PROCEED
"""

if __name__ == "__main__":
    print(__doc__)
    print("\n" + "="*80)
    print("ASPIRE BOOTSTRAP QUICK START")
    print("="*80)
    print(QUICK_START)
    print("\n" + "="*80)
    print("SAFETY CHECKLIST")
    print("="*80)
    print(SAFETY_CHECKLIST)
