from trader_advisor.config.runtime import RuntimeConfig
from trader_advisor.orchestration.pipeline import choose_pipeline_path
from trader_advisor.orchestration.state import AdvisorState
from trader_advisor.models.recommendation import Recommendation


def test_refresh_exact_match():
    cfg = RuntimeConfig.load()
    assert choose_pipeline_path("Refresh!!", cfg) == "full_recompute"
    assert choose_pipeline_path("refresh!!", cfg) == "incremental"


def test_watchlist_and_scanner_limits():
    cfg = RuntimeConfig.load()
    state = AdvisorState(watchlist=[f"S{i}" for i in range(30)])
    state.enforce_watchlist_limit(cfg)
    state.mark_scanner_add("AAA", cfg)
    state.mark_scanner_add("BBB", cfg)
    try:
        state.mark_scanner_add("CCC", cfg)
        assert False
    except ValueError:
        assert True


def test_recommendation_required_fields():
    rec = Recommendation(
        symbol="AAPL",
        action="Buy",
        confidence=0.7,
        key_drivers=["earnings revision"],
        invalidation_condition="Break below 50D MA",
    )
    rec.validate()
