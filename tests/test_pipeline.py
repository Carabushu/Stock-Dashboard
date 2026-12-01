import json

import pandas as pd
import pytest

from pipeline import fetch, watchlist


def test_add_remove_normalises(tmp_path):
    p = tmp_path / "w.json"
    p.write_text(json.dumps({"stocks": ["AAPL"], "forex": []}))
    data = watchlist.load(p)
    assert watchlist.add(data, "stocks", ["tsla", "AAPL"]) == ["TSLA"]
    assert watchlist.add(data, "forex", ["eur/usd", "EURRON=X"]) == ["EURUSD", "EURRON"]
    assert watchlist.remove(data, "stocks", ["aapl"]) == ["AAPL"]
    watchlist.save(data, p)
    assert watchlist.load(p) == {"stocks": ["TSLA"], "forex": ["EURUSD", "EURRON"]}


@pytest.mark.parametrize("section,bad", [("forex", "EUR"), ("stocks", "BAD TICKER")])
def test_rejects_bad_symbols(section, bad):
    with pytest.raises(ValueError):
        watchlist.normalise(section, bad)


def _frame():
    idx = pd.to_datetime(["2026-11-27", "2026-11-28", "2026-11-30"])
    return pd.DataFrame(
        {"Open": [1, 2, 3], "High": [2, 3, 4], "Low": [0.5, 1, 2],
         "Close": [1.5, None, 3.0], "Volume": [10, 20, 30]}, index=idx)


def test_history_and_quote():
    rows = fetch.history_to_records(_frame())
    assert [r["date"] for r in rows] == ["2026-11-27", "2026-11-30"]  # NaN close dropped
    q = fetch.quote_from_history(rows)
    assert q["price"] == 3.0 and q["change_pct"] == 100.0


def test_yahoo_symbol():
    assert fetch.yahoo_symbol("forex", "EURRON") == "EURRON=X"
    assert fetch.yahoo_symbol("stocks", "AAPL") == "AAPL"


def test_parse_fred_csv_skips_missing():
    csv = "observation_date,UNRATE\n2026-09-01,4.2\n2026-10-01,.\n"
    assert fetch.parse_fred_csv(csv) == [{"date": "2026-09-01", "value": 4.2}]


def test_build_snapshot_uses_fetcher_and_keeps_errors():
    calls = []

    def fake(section, sym):
        calls.append((section, sym))
        return {"symbol": sym, "error": "boom"} if sym == "BAD" else {"symbol": sym, "history": []}

    snap = fetch.build_snapshot({"stocks": ["AAPL", "BAD"], "forex": ["EURUSD"], "benchmark": "SPY"}, fake)
    assert set(snap["stocks"]) == {"AAPL", "BAD"} and "error" in snap["stocks"]["BAD"]
    assert ("forex", "EURUSD") in calls and snap["benchmark"]["symbol"] == "SPY"
