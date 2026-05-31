from stock_watchlist_tracker.valuation import tech_reasonableness


def test_tech_reasonableness_marks_reasonable_when_metrics_are_moderate():
    score, label, summary = tech_reasonableness(
        {
            "forwardPE": 24,
            "pegRatio": 1.4,
            "priceToSalesTrailing12Months": 8,
            "priceToBook": 6,
            "fiftyTwoWeekLow": 80,
            "fiftyTwoWeekHigh": 180,
        },
        close=120,
    )

    assert score == 100
    assert label == "reasonable"
    assert "Forward PE" in summary


def test_tech_reasonableness_handles_missing_data():
    score, label, summary = tech_reasonableness({}, close=None)

    assert score is None
    assert label == "insufficient_data"
    assert "不足" in summary
