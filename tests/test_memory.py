from datetime import datetime

from trader_advisor.memory.stock_store import StockMemory


def test_follow_up_truncation():
    memory = StockMemory(symbol="MSFT", thesis="x", invalidation_condition="y")
    memory.add_follow_up("q1")
    memory.add_follow_up("q2")
    memory.add_follow_up("q3")
    memory.add_follow_up("q4")
    assert memory.follow_ups == ["q2", "q3", "q4"]
