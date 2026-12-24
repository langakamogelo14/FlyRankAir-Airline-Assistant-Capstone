from backend.workflows.ticket_flow import run_decision_nodes


def test_disruption_path():
    res, path = run_decision_nodes("My flight was delayed by 3 hours")
    assert res["category"] == "flight_delay_cancellation"
    assert "Node 1: Disruption/Critical? -> YES" in path


def test_refund_path():
    res, path = run_decision_nodes("I was charged twice for my ticket")
    assert res["category"] == "refunds_billing"
    assert "Node 2: Money/Booking change? -> YES" in path


def test_baggage_path():
    res, path = run_decision_nodes("My suitcase is missing at arrivals")
    assert res["category"] == "baggage_issue"
    assert "Node 3: Travel Ops? -> YES" in path
