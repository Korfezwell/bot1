from __future__ import annotations

import argparse
import os

import ccxt
import pandas as pd

from backtest import backtest
from exchange import create_exchange
from strategy import generate_signals

TIMEFRAMES = ("1m", "3m", "5m", "15m", "30m", "1h", "4h")


def candles(exchange: ccxt.Exchange, symbol: str, timeframe: str, limit: int = 1000) -> pd.DataFrame:
    raw = exchange.fetch_ohlcv(symbol, timeframe=timeframe, limit=limit)
    frame = pd.DataFrame(raw, columns=["timestamp", "open", "high", "low", "close", "volume"])
    frame["timestamp"] = pd.to_datetime(frame["timestamp"], unit="ms", utc=True)
    frame.set_index("timestamp", inplace=True)
    return frame


def aggregate_10m(exchange: ccxt.Exchange, symbol: str, limit: int = 1000) -> pd.DataFrame:
    frame = candles(exchange, symbol, "5m", limit)
    return frame.resample("10min").agg({
        "open": "first", "high": "max", "low": "min", "close": "last", "volume": "sum"
    }).dropna()


def main() -> None:
    parser = argparse.ArgumentParser(description="Binance Spot/Futures EMA-RSI-ATR bot")
    parser.add_argument("--kind", choices=("spot", "futures"), default="spot")
    parser.add_argument("--symbol", default="BTC/USDT")
    parser.add_argument("--timeframe", choices=TIMEFRAMES + ("10m",), default="15m")
    parser.add_argument("--mode", choices=("dry-run", "backtest", "live"), default="dry-run")
    args = parser.parse_args()

    if args.mode == "live":
        raise SystemExit("Live trading is intentionally disabled in this initial version. Use backtest or dry-run.")

    exchange = create_exchange(
        args.kind,
        os.getenv("BINANCE_API_KEY", ""),
        os.getenv("BINANCE_API_SECRET", ""),
        dry_run=True,
    )

    if args.timeframe == "10m":
        data = aggregate_10m(exchange, args.symbol)
    else:
        data = candles(exchange, args.symbol, args.timeframe)

    signals = generate_signals(data, args.kind)
    latest = int(signals.iloc[-1])

    if args.mode == "backtest":
        result = backtest(data, signals)
        print(result)
    else:
        print({
            "kind": args.kind,
            "symbol": args.symbol,
            "timeframe": args.timeframe,
            "signal": "long" if latest == 1 else "short" if latest == -1 else "flat",
            "mode": "DRY-RUN — no orders placed",
        })


if __name__ == "__main__":
    main()
