from __future__ import annotations

from dataclasses import dataclass
import pandas as pd


@dataclass
class BacktestResult:
    equity: float
    net_profit: float
    return_pct: float
    trades: int


def backtest(
    data: pd.DataFrame,
    signals: pd.Series,
    initial_equity: float = 1000.0,
    fee: float = 0.001,
    slippage: float = 0.0005,
) -> BacktestResult:
    """Simple close-to-close backtest. Intended for validation, not a profit forecast."""
    equity = initial_equity
    position = 0
    trades = 0

    for i in range(1, len(data)):
        target = int(signals.iloc[i - 1])
        price = float(data["close"].iloc[i])

        if target != position:
            equity *= 1 - fee - slippage
            position = target
            trades += 1

        if position:
            previous = float(data["close"].iloc[i - 1])
            equity *= 1 + position * (price - previous) / previous

    return BacktestResult(
        equity=equity,
        net_profit=equity - initial_equity,
        return_pct=(equity / initial_equity - 1) * 100,
        trades=trades,
    )
