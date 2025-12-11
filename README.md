# Binance Kline Fetcher

English | Русский (ниже)

Small CLI script to download Binance OHLCV (spot or USDT-m futures) to CSV with caching-friendly filenames. Choose pairs, market, interval, and lookback in the console (or via env/config) — data lands in `data/` with unique names.

## Features
- Spot or futures (USDT-m) klines.
- Pairs via prompt or env/config; multiple pairs comma-separated.
- Menu of all Binance intervals (1m–1M).
- Lookback in days (default 30), paginated fetch with rate-limit friendly pauses.
- Unique CSV names: `<PAIR>_<INTERVAL>_<MARKET>_<timestamp>.csv` under `data/`.

## Quick start
```bash
cd binance-kline-fetcher
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python main.py
# you will be prompted for pairs/market/interval/lookback unless set via env
```

## Config / env
- `config.py`: defaults for pairs, market, intervals, data dir.
- Env vars (optional):
  - `BKC_PAIRS=BTCUSDT,ETHUSDT` (comma-separated)
  - `BKC_MARKET=spot|futures`
  - `BKC_INTERVAL=15m` (skips prompt)
  - `BKC_LOOKBACK_DAYS=30`

## How it works
1. Load defaults/env, prompt for missing choices.
2. Hit Binance klines endpoint (spot or futures) in 1000-bar chunks.
3. Save deduped/sorted CSVs to `data/`.

## Data
- CSV files land in `data/` (created automatically). Not tracked in git.

---

## Binance Kline Fetcher (Русский)

Небольшой CLI-скрипт для скачивания OHLCV с Binance (spot или фьючерсы USDT-m) в CSV. Пары, маркет, таймфрейм и окно задаются через консоль или переменные окружения. Файлы сохраняются в `data/` с уникальными именами.

### Возможности
- Spot или фьючерсы (USDT-m) на выбор.
- Пары через ввод или env, несколько через запятую.
- Все таймфреймы Binance (1m–1M) в меню.
- Окно в днях (по умолчанию 30), пагинация с паузами.
- Имена CSV: `<ПАРА>_<ТФ>_<MARKET>_<timestamp>.csv` в `data/`.

### Быстрый старт
```bash
cd binance-kline-fetcher
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python main.py
# если нужные параметры не заданы в env, скрипт спросит их в консоли
```

### Настройки / env
- `config.py`: дефолты для пар, маркета, таймфреймов, пути `data/`.
- Переменные окружения (опционально):
  - `BKC_PAIRS=BTCUSDT,ETHUSDT`
  - `BKC_MARKET=spot|futures`
  - `BKC_INTERVAL=15m`
  - `BKC_LOOKBACK_DAYS=30`

### Как работает
1. Загружает env/дефолты, спрашивает недостающие параметры.
2. Тянет klines Binance (spot или futures) блоками по 1000 свечей.
3. Сохраняет очищенный CSV в `data/`.

### Данные
- CSV складываются в `data/` (создаётся автоматически), не коммитятся в git.
