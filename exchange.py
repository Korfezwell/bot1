import ccxt


def create_exchange(kind: str, api_key: str = "", api_secret: str = "", dry_run: bool = True):
    """Create a Binance exchange for spot or USDT-M futures."""
    options = {}
    if kind == "spot":
        exchange = ccxt.binance({
            "apiKey": api_key,
            "secret": api_secret,
            "enableRateLimit": True,
            "options": {"defaultType": "spot", "adjustForTimeDifference": True},
        })
    elif kind == "futures":
        exchange = ccxt.binance({
            "apiKey": api_key,
            "secret": api_secret,
            "enableRateLimit": True,
            "options": {"defaultType": "future", "adjustForTimeDifference": True},
        })
    else:
        raise ValueError("kind must be 'spot' or 'futures'")

    if dry_run:
        exchange.set_sandbox_mode(True)
    return exchange
