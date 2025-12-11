from __future__ import annotations

import os
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import List, Optional

import pandas as pd
import requests

import config


def _input_with_default(prompt: str, default: str) -> str:
    try:
        value = input(f"{prompt} [{default}]: ").strip()
        return value or default
    except EOFError:
        return default


def choose_market(default_market: str) -> str:
    choices = {"1": "spot", "2": "futures"}
    print("Select market:\n 1) spot (default)\n 2) futures")
    pick = _input_with_default("Enter choice", "1")
    return choices.get(pick, default_market if default_market in choices.values() else "spot")


def choose_pairs(default_pairs: List[str]) -> List[str]:
    print("Enter pairs comma-separated (e.g., BTCUSDT,ETHUSDT). Leave empty to use config/env defaults.")
    raw = _input_with_default("Pairs", ",".join(default_pairs))
    pairs = [p.strip().upper() for p in raw.split(",") if p.strip()]
    return pairs or default_pairs


def choose_interval(default_interval: Optional[str]) -> str:
    print("Select interval to download:")
    for idx, iv in enumerate(config.INTERVALS, start=1):
        print(f" {idx}) {iv}")
    default_idx = config.INTERVALS.index(default_interval) + 1 if default_interval in config.INTERVALS else 1
    pick = _input_with_default("Enter choice", str(default_idx))
    try:
        idx = int(pick)
        if 1 <= idx <= len(config.INTERVALS):
            return config.INTERVALS[idx - 1]
    except Exception:
        pass
    return config.INTERVALS[0]


def choose_lookback(default_days: int) -> int:
    val = _input_with_default("Lookback days", str(default_days))
    try:
        return max(1, int(val))
    except Exception:
        return default_days


def _to_millis(dt: datetime) -> int:
    return int(dt.timestamp() * 1000)


def fetch_klines(base_url: str, symbol: str, interval: str, start: datetime, end: datetime) -> pd.DataFrame:
    params = {"symbol": symbol.upper(), "interval": interval, "limit": 1000}
    params["startTime"] = _to_millis(start)
    params["endTime"] = _to_millis(end)
    url = f"{base_url}/api/v3/klines" if "api.binance.com" in base_url else f"{base_url}/fapi/v1/klines"
    resp = requests.get(url, params=params, timeout=30)
    resp.raise_for_status()
    raw = resp.json()
    if not raw:
        return pd.DataFrame(columns=["open_time", "open", "high", "low", "close", "volume", "close_time"])
    cols = [
        "open_time",
        "open",
        "high",
        "low",
        "close",
        "volume",
        "close_time",
        "quote_asset_volume",
        "number_of_trades",
        "taker_buy_base_asset_volume",
        "taker_buy_quote_asset_volume",
        "ignore",
    ]
    df = pd.DataFrame(raw, columns=cols)
    df["open_time"] = pd.to_datetime(df["open_time"], unit="ms", utc=True)
    df["close_time"] = pd.to_datetime(df["close_time"], unit="ms", utc=True)
    numeric_cols = ["open", "high", "low", "close", "volume"]
    df[numeric_cols] = df[numeric_cols].astype(float)
    return df[["open_time", "open", "high", "low", "close", "volume", "close_time"]]


def download_history(base_url: str, symbol: str, interval: str, days: int) -> pd.DataFrame:
    end = datetime.now(timezone.utc)
    start = end - timedelta(days=days)
    frames = []
    cursor = start
    interval_td = pd.to_timedelta(interval)
    while cursor < end:
        chunk_end = min(cursor + interval_td * 1000, end)
        df = fetch_klines(base_url, symbol, interval, cursor, chunk_end)
        if df.empty:
            break
        frames.append(df)
        cursor = df["open_time"].max() + interval_td
        time.sleep(0.2)  # be polite
    if not frames:
        return pd.DataFrame(columns=["open_time", "open", "high", "low", "close", "volume", "close_time"])
    combined = pd.concat(frames, ignore_index=True)
    combined = combined.drop_duplicates(subset=["open_time"]).sort_values("open_time").reset_index(drop=True)
    return combined


def save_csv(df: pd.DataFrame, symbol: str, interval: str, market: str) -> Path:
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = config.DATA_DIR / f"{symbol}_{interval}_{market}_{ts}.csv"
    df.to_csv(path, index=False)
    return path


def main() -> None:
    settings = config.load_settings()
    market = settings.market if settings.market in {"spot", "futures"} else "spot"
    if settings.market not in {"spot", "futures"}:
        print("Unknown market in config/env; defaulting to spot")

    # Prompt for pairs if env not set explicitly
    pairs = settings.pairs if "BKC_PAIRS" in os.environ else choose_pairs(settings.pairs)

    if "BKC_MARKET" not in os.environ:
        market = choose_market(market)
    base_url = config.SPOT_BASE_URL if market == "spot" else config.FUTURES_BASE_URL

    if "BKC_INTERVAL" in os.environ and settings.interval:
        interval = settings.interval
    else:
        interval = choose_interval(settings.interval)

    lookback_days = settings.lookback_days if "BKC_LOOKBACK_DAYS" in os.environ else choose_lookback(settings.lookback_days)

    print(f"\nStarting download: market={market}, interval={interval}, lookback={lookback_days}d")
    for pair in pairs:
        print(f"Fetching {pair}...")
        df = download_history(base_url, pair, interval, lookback_days)
        if df.empty:
            print(f"  No data returned for {pair}")
            continue
        path = save_csv(df, pair, interval, market)
        print(f"  Saved {len(df)} rows to {path}")
    print("\nDone.")


if __name__ == "__main__":
    main()
