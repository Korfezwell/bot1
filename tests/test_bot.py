import pandas as pd

from backtest import backtest
from strategy import generate_signals


def test_backtest_and_spot_signal():
    index = pd.date_range("2025-01-01", periods=100, freq="15min")
    close = pd.Series(range(100, 200), index=index, dtype=float)
    frame = pd.DataFrame({
        "open": close,
        "high": close + 2,
        "low": close - 2,
        "close": close,
        "volume": 1,
    })
    signals = generate_signals(frame, "spot")
    result = backtest(frame, signals)
    assert len(signals) == len(frame)
    assert result.trades >= 0
