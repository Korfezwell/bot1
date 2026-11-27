from __future__ import annotations

import numpy as np
import pandas as pd

from config import StrategyConfig


def ema(series: pd.Series, period: int) -> pd.Series:
    return series.ewm(span=period, adjust=False).mean()


def rsi(series: pd.Series, period: int) -> pd.Series:
    delta = series.diff()
    gain = delta.clip(lower=0).ewm(alpha=1 / period, adjust=False).mean()
    loss = (-delta.clip(upper=0)).ewm(alpha=1 / period, adjust=False).mean()
    rs = gain / loss.replace(0, np.nan)
    return 100 - (100 / (1 + rs))


def atr(data: pd.DataFrame, period: int) -> pd.Series:
    high, low, close = data["high"], data["low"], data["close"]
    prev_close = close.shift(1)
    tr = pd.concat([
        high - low,
        (high - prev_close).abs(),
        (low - prev_close).abs(),
    ], axis=1).max(axis=1)
    return tr.ewm(alpha=1 / period, adjust=False).mean()


def generate_signals(data: pd.DataFrame, kind: str, config: StrategyConfig = StrategyConfig()) -> pd.Series:
    """Return 1 for long, -1 for short (futures only), and 0 for flat."""
    fast = ema(data["close"], config.ema_fast)
    slow = ema(data["close"], config.ema_slow)
    momentum = rsi(data["close"], config.rsi_period)

    long_signal = (fast > slow) & (momentum > config.rsi_long)
    if kind == "futures":
        short_signal = (fast < slow) & (momentum < config.rsi_short)
        return pd.Series(np.where(long_signal, 1, np.where(short_signal, -1, 0)), index=data.index)
    return pd.Series(np.where(long_signal, 1, 0), index=data.index)
