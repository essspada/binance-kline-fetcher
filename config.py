from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

# Default markets and pairs
DEFAULT_PAIRS = ["BTCUSDT", "ETHUSDT"]
DEFAULT_MARKET = "spot"  # "spot" or "futures"

# Binance endpoints
SPOT_BASE_URL = "https://api.binance.com"
FUTURES_BASE_URL = "https://fapi.binance.com"

# Available intervals (Binance spot/futures share the same set for klines)
INTERVALS = [
    "1m",
    "2m",
    "3m",
    "5m",
    "15m",
    "30m",
    "1h",
    "2h",
    "4h",
    "6h",
    "8h",
    "12h",
    "1d",
    "3d",
    "1w",
    "1M",
]

# Default lookback in days if user doesn't specify
DEFAULT_LOOKBACK_DAYS = 30


@dataclass
class Settings:
    pairs: list[str]
    market: str
    interval: str | None
    lookback_days: int


def load_settings() -> Settings:
    env_pairs = os.environ.get("BKC_PAIRS", "")
    pairs = [p.strip().upper() for p in env_pairs.split(",") if p.strip()] or DEFAULT_PAIRS
    market = os.environ.get("BKC_MARKET", DEFAULT_MARKET).lower()
    interval = os.environ.get("BKC_INTERVAL")
    lookback_days = int(os.environ.get("BKC_LOOKBACK_DAYS", DEFAULT_LOOKBACK_DAYS))
    return Settings(
        pairs=pairs,
        market=market,
        interval=interval,
        lookback_days=lookback_days,
    )
