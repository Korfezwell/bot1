from __future__ import annotations

from dataclasses import dataclass

@dataclass(frozen=True)
class StrategyConfig:
    ema_fast: int = 20
    ema_slow: int = 50
    rsi_period: int = 14
    atr_period: int = 14
    rsi_long: float = 55.0
    rsi_short: float = 45.0
    atr_stop_multiple: float = 1.5
    atr_take_profit_multiple: float = 2.5
