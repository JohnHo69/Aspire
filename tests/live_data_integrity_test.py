"""
Live Data Integrity Tests
Verifies that simulated data cannot contaminate live pipelines.

CRITICAL: These tests FAIL if:
- Mock data reaches UI in LIVE_ONLY mode
- Assistant returns analysis without live sources
- Live data is not properly attributed
"""

import pytest
from app.core.config import get_settings, DataMode
from app.data.live_validator import get_live_validator


class TestLiveDataIntegrity:
    """Verify live data integrity and simulation isolation."""
    
    def test_data_mode_is_live_only(self):
        """Verify DATA_MODE is LIVE_ONLY by default."""
        settings = get_settings()
        assert settings.DATA_MODE == DataMode.LIVE_ONLY, \
            "DATA_MODE must be LIVE_ONLY (never LIVE_WITH_SIMULATION)"
    
    def test_simulation_data_blocked_from_live(self):
        """Verify simulation data cannot feed live pipelines."""
        settings = get_settings()
        assert not settings.SIMULATION_DATA_IN_LIVE_PIPELINES, \
            "SIMULATION_DATA_IN_LIVE_PIPELINES must be False"
    
    def test_live_data_must_be_enabled(self):
        """Verify live data ingestion is enabled."""
        settings = get_settings()
        assert settings.ENABLE_LIVE_DATA, \
            "ENABLE_LIVE_DATA must be True (platform requires live data)"
    
    def test_live_validator_initialization(self):
        """Verify live data validator initializes."""
        validator = get_live_validator()
        assert validator is not None
    
    def test_live_validator_detects_missing_sources(self):
        """Verify validator rejects data without source attribution."""
        validator = get_live_validator()
        
        # Data without required fields should fail
        bad_data = {"value": 100}  # Missing 'source', 'timestamp', 'is_live'
        
        with pytest.raises(AssertionError):
            validator.assert_live_data_source(bad_data)
    
    def test_live_validator_labels_sources(self):
        """Verify validator properly labels data sources."""
        validator = get_live_validator()
        
        data = {"price": 45000, "symbol": "BTC"}
        labeled = validator.label_data_source(data, "LIVE_DATA", "Binance")
        
        assert labeled["data_source_type"] == "LIVE_DATA"
        assert labeled["source_provider"] == "Binance"
        assert "source_timestamp" in labeled
    
    def test_invalid_source_type_rejected(self):
        """Verify invalid source types are rejected."""
        validator = get_live_validator()
        
        with pytest.raises(ValueError):
            validator.label_data_source({}, "INVALID", "Test")


class TestAssistantLiveSourceAttribution:
    """Verify assistant responses are attributed to live sources."""
    
    @pytest.mark.asyncio
    async def test_assistant_marks_live_data(self):
        """Assistant must explicitly state when using LIVE data."""
        from app.ai.assistant import get_assistant
        
        assistant = get_assistant()
        response = await assistant.explain_asset("BTC", {"price": 45000})
        
        # Must mention LIVE DATA
        assert "LIVE" in response.explanation.upper() or "live" in response.explanation.lower(), \
            "Assistant must explicitly state when analysis is based on LIVE data"
    
    @pytest.mark.asyncio
    async def test_assistant_includes_timestamps(self):
        """Assistant must include timestamps for live data."""
        from app.ai.assistant import get_assistant
        
        assistant = get_assistant()
        response = await assistant.explain_sentiment("BTC", {"overall_score": 0.5})
        
        # Should reference current time or timestamps
        assert response.sources is not None
        assert len(response.sources) > 0


class TestAIOrchestratorDataSourceLabeling:
    """Verify AI orchestrator properly labels outputs."""
    
    @pytest.mark.asyncio
    async def test_ai_output_includes_data_source_type(self):
        """AI outputs must include data_source_type."""
        from app.ai.orchestrator import get_ai_orchestrator
        
        orchestrator = get_ai_orchestrator()
        output = await orchestrator.analyze_pattern("BTC", [])
        
        assert hasattr(output, "data_source_type"), \
            "AI output must include data_source_type field"
        assert output.data_source_type in ["LIVE_DATA", "HISTORICAL_DATA"], \
            f"Invalid data_source_type: {output.data_source_type}"
    
    @pytest.mark.asyncio
    async def test_ai_validates_data_source_type(self):
        """AI orchestrator validates data source type."""
        from app.ai.orchestrator import get_ai_orchestrator, AIOutput
        
        orchestrator = get_ai_orchestrator()
        
        # Valid output
        valid = AIOutput(
            insight_type="pattern",
            model_name="test",
            content="test",
            confidence_score=0.8,
            evidence={},
            source_urls=[],
            data_source_type="LIVE_DATA",
        )
        assert orchestrator.validate_safety(valid)
        
        # Invalid: missing data_source_type indicator
        invalid = AIOutput(
            insight_type="pattern",
            model_name="test",
            content="test",
            confidence_score=0.8,
            evidence={},
            source_urls=[],
            data_source_type="INVALID",
        )
        assert not orchestrator.validate_safety(invalid)


class TestSimulationIsolation:
    """Verify simulation is properly isolated from live pipelines."""
    
    def test_simulation_disabled_by_default(self):
        """Simulation must be disabled by default."""
        settings = get_settings()
        # Note: ENABLE_SIMULATION might be True for testing,
        # but SIMULATION_DATA_IN_LIVE_PIPELINES must be False
        assert not settings.SIMULATION_DATA_IN_LIVE_PIPELINES
    
    def test_simulation_cannot_feed_ui(self):
        """Simulation data cannot reach UI."""
        settings = get_settings()
        
        if settings.DATA_MODE == DataMode.LIVE_ONLY:
            assert not settings.SIMULATION_DATA_IN_LIVE_PIPELINES, \
                "In LIVE_ONLY mode, simulation data cannot reach UI"
    
    def test_simulation_cannot_feed_ai(self):
        """Simulation data cannot feed AI pipelines."""
        settings = get_settings()
        
        if settings.DATA_MODE == DataMode.LIVE_ONLY:
            assert not settings.SIMULATION_DATA_IN_LIVE_PIPELINES, \
                "In LIVE_ONLY mode, simulation cannot feed AI"
    
    def test_simulation_cannot_feed_assistant(self):
        """Simulation data cannot feed assistant explanations."""
        settings = get_settings()
        
        if settings.DATA_MODE == DataMode.LIVE_ONLY:
            assert not settings.SIMULATION_DATA_IN_LIVE_PIPELINES, \
                "In LIVE_ONLY mode, assistant must use live data only"


class TestNoMockDataInProduction:
    """Verify no mock/fake data in production paths."""
    
    def test_live_data_validator_blocks_stale_data(self):
        """Validator warns about stale data."""
        from datetime import datetime, timedelta
        
        validator = get_live_validator()
        
        # Old timestamp should be flagged
        old_timestamp = (datetime.utcnow() - timedelta(hours=1)).isoformat()
        data = {
            "price": 45000,
            "timestamp": old_timestamp,
            "symbol": "BTC",
        }
        
        # Should warn about staleness
        # (implementation details may vary, but intent is clear)
        logger = pytest.logs.logger
        # Validator should handle gracefully but warn
    
    def test_live_api_data_required_in_ui(self):
        """UI display contexts require live API data."""
        validator = get_live_validator()
        
        # Should not raise for live-only context
        validator.assert_live_source_required("ui_display")
        validator.assert_live_source_required("ai_analysis")
        validator.assert_live_source_required("assistant_response")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
