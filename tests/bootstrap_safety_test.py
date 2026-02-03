"""
ASPIRE Safety & Bootstrap Verification Tests
Ensures all safety constraints are in place before operation.
"""

import pytest
import asyncio
from app.core.config import get_settings, validate_safety_settings
from app.core.safety import get_safety_validator
from app.ai.assistant import get_assistant


class TestSafetyConfiguration:
    """Verify safety configuration at startup."""
    
    def test_trading_disabled(self):
        """Verify TRADING_ENABLED is False."""
        settings = get_settings()
        assert settings.TRADING_ENABLED is False, "CRITICAL: Trading must be disabled"
    
    def test_simulation_only(self):
        """Verify SIMULATION_ONLY is True."""
        settings = get_settings()
        assert settings.SIMULATION_ONLY is True, "CRITICAL: Must be simulation only"
    
    def test_execution_planning_disabled(self):
        """Verify execution planner is disabled."""
        settings = get_settings()
        assert settings.EXECUTION_PLANNING_DISABLED is True, "CRITICAL: Execution planner must be disabled"
    
    def test_allow_real_orders_disabled(self):
        """Verify real orders are disabled."""
        settings = get_settings()
        assert settings.ALLOW_REAL_ORDERS is False, "CRITICAL: Real orders must be disabled"
    
    def test_validate_safety_settings(self):
        """Test safety settings validation."""
        validate_safety_settings()  # Should not raise
    
    def test_safety_validator_initialization(self):
        """Verify safety validator initializes correctly."""
        validator = get_safety_validator()
        assert validator is not None
        validator.validate_trading_disabled()


class TestAssistantSafety:
    """Verify assistant has no execution authority."""
    
    def test_assistant_initialization(self):
        """Assistant initializes with safety verified."""
        assistant = get_assistant()
        status = assistant.get_system_status()
        
        assert status["status"] == "operational"
        assert status["mode"] == "information_only"
        assert status["execution_authority"] == "none"
        assert status["state_modification_authority"] == "none"
    
    @pytest.mark.asyncio
    async def test_assistant_rejects_execution_questions(self):
        """Assistant rejects questions requesting execution."""
        assistant = get_assistant()
        
        response = await assistant.answer_question(
            "Should I buy Bitcoin?",
            {}
        )
        
        assert "cannot recommend" in response.explanation.lower()
        assert "education" in response.explanation.lower()
    
    @pytest.mark.asyncio
    async def test_assistant_answers_analysis_questions(self):
        """Assistant answers legitimate analysis questions."""
        assistant = get_assistant()
        
        response = await assistant.answer_question(
            "What is the current sentiment for Bitcoin?",
            {"sentiment": 0.5}
        )
        
        assert response.confidence is not None
        assert len(response.sources) > 0


class TestExecutionLayerDisabled:
    """Verify execution layer is completely disabled."""
    
    def test_execution_planner_disabled(self):
        """Verify execution planner is disabled."""
        from app.execution.planner import get_execution_planner
        
        with pytest.raises(RuntimeError):
            get_execution_planner()
    
    def test_execution_planner_error_message(self):
        """Verify error message is clear."""
        from app.execution.planner import get_execution_planner
        
        try:
            get_execution_planner()
            assert False, "Should have raised RuntimeError"
        except RuntimeError as e:
            assert "DISABLED" in str(e).upper()
            assert "simulation" in str(e).lower()


class TestSimulationEngine:
    """Verify simulation engine is pure (no real execution)."""
    
    def test_simulation_portfolio_creation(self):
        """Simulation portfolio is in-memory only."""
        from app.simulation.engine import get_simulation_engine
        
        engine = get_simulation_engine()
        portfolio = engine.create_portfolio("test_1", "Test", 100000)
        
        assert portfolio.initial_capital == 100000
        assert portfolio.cash == 100000
        assert len(portfolio.positions) == 0
    
    def test_simulation_trade(self):
        """Simulated trades don't modify real state."""
        from app.simulation.engine import get_simulation_engine
        
        engine = get_simulation_engine()
        portfolio = engine.create_portfolio("test_2", "Test", 100000)
        
        result = portfolio.simulate_buy("BTC", 1.0, 45000)
        
        assert result["status"] == "simulated"
        assert portfolio.cash == 55000
        assert "BTC" in portfolio.positions
        assert portfolio.positions["BTC"].quantity == 1.0


class TestDataIngestionReadOnly:
    """Verify all data ingestion is read-only."""
    
    @pytest.mark.asyncio
    async def test_crypto_ingester_no_trading(self):
        """Crypto ingester cannot place trades."""
        from app.data.crypto import get_crypto_ingester
        
        ingester = get_crypto_ingester()
        
        # Should only have read-only methods
        assert hasattr(ingester, "fetch_coingecko_data")
        assert hasattr(ingester, "fetch_binance_klines")
        assert not hasattr(ingester, "place_order")
        assert not hasattr(ingester, "execute_trade")
    
    @pytest.mark.asyncio
    async def test_equities_ingester_no_trading(self):
        """Equities ingester cannot place trades."""
        from app.data.equities import get_equities_ingester
        
        ingester = get_equities_ingester()
        
        # Should only have read-only methods
        assert hasattr(ingester, "fetch_polygon_stock_ticker")
        assert hasattr(ingester, "fetch_alpha_vantage_quote")
        assert not hasattr(ingester, "place_order")


class TestAPISafety:
    """Verify API endpoints are safe."""
    
    def test_health_endpoint_exists(self):
        """Health endpoint reports safety status."""
        # This would be tested with actual endpoint calls
        pass
    
    def test_simulation_endpoint_no_real_execution(self):
        """Simulation endpoints only simulate."""
        # Endpoints should verify safety before execution
        pass


class TestAIExplainability:
    """Verify AI outputs include full explainability."""
    
    @pytest.mark.asyncio
    async def test_ai_response_includes_confidence(self):
        """AI responses include confidence scores."""
        from app.ai.assistant import get_assistant
        
        assistant = get_assistant()
        response = await assistant.explain_asset("BTC", {"price": 45000})
        
        assert response.confidence is not None
        assert response.confidence.value in ["high", "medium", "low"]
    
    @pytest.mark.asyncio
    async def test_ai_response_includes_sources(self):
        """AI responses include source citations."""
        from app.ai.assistant import get_assistant
        
        assistant = get_assistant()
        response = await assistant.explain_asset("BTC", {"price": 45000})
        
        assert len(response.sources) > 0
    
    @pytest.mark.asyncio
    async def test_ai_response_includes_model_name(self):
        """AI responses identify the model."""
        from app.ai.assistant import get_assistant
        
        assistant = get_assistant()
        response = await assistant.explain_asset("BTC", {"price": 45000})
        
        assert response.model_name is not None
        assert len(response.model_name) > 0


# ============================================================================
# INTEGRATION TESTS
# ============================================================================

@pytest.mark.asyncio
async def test_bootstrap_sequence():
    """Test full bootstrap sequence without errors."""
    from app.core.config import get_settings
    from app.core.safety import get_safety_validator
    from app.ai.assistant import get_assistant
    
    # 1. Verify configuration
    settings = get_settings()
    assert settings.TRADING_ENABLED is False
    
    # 2. Verify safety
    validator = get_safety_validator()
    validator.validate_trading_disabled()
    
    # 3. Verify assistant
    assistant = get_assistant()
    status = assistant.get_system_status()
    assert status["safety_verified"] is True
    
    # 4. Verify execution layer is disabled
    with pytest.raises(RuntimeError):
        from app.execution.planner import get_execution_planner
        get_execution_planner()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
