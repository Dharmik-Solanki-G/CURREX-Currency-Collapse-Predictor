import time

import numpy as np
import pandas as pd
import requests
import yfinance as yf

# ISO4217 aliases when Yahoo / free API disagree with our universe list
_CCY_API_ALIAS = {"VEF": "VES"}

# Cached USD-per-unit map from open.er-api.com (base USD): rate[X] = units of X per 1 USD → USD per 1 X = 1/rate[X]
_BULK_USD_PER_UNIT: dict[str, float] | None = None
_BULK_TS: float = 0.0
_BULK_TTL_SEC = 300.0


def _compute_rsi(close_prices, period: int = 14) -> float:
    delta = close_prices.diff()
    gain = delta.clip(lower=0).rolling(period).mean()
    loss = (-delta.clip(upper=0)).rolling(period).mean()
    rs = gain / (loss.replace(0, np.nan))
    rsi = 100 - (100 / (1 + rs))
    return float(rsi.iloc[-1]) if not np.isnan(rsi.iloc[-1]) else 50.0


def _as_1d_series(col) -> pd.Series:
    """yfinance can return Close as Series or one-column DataFrame (MultiIndex tickers)."""
    if col is None:
        raise ValueError("missing column")
    if isinstance(col, pd.DataFrame):
        if col.shape[1] >= 1:
            return col.iloc[:, 0]
    if isinstance(col, pd.Series):
        return col
    raise TypeError("unexpected close type")


def get_bulk_usd_per_unit() -> dict[str, float]:
    """Refresh (if stale) and return map: currency ISO → USD per 1 unit of that currency."""
    global _BULK_USD_PER_UNIT, _BULK_TS
    now = time.time()
    if _BULK_USD_PER_UNIT is not None and now - _BULK_TS < _BULK_TTL_SEC:
        return _BULK_USD_PER_UNIT
    try:
        r = requests.get("https://open.er-api.com/v6/latest/USD", timeout=25)
        r.raise_for_status()
        j = r.json()
        conv = j.get("rates") or j.get("conversion_rates") or {}
        m: dict[str, float] = {"USD": 1.0}
        for k, v in conv.items():
            try:
                fv = float(v)
                if fv > 0:
                    m[k] = 1.0 / fv
            except (TypeError, ValueError):
                pass
        _BULK_USD_PER_UNIT = m
        _BULK_TS = now
        return m
    except Exception:
        return _BULK_USD_PER_UNIT or {"USD": 1.0}


def _spot_usd_free_api(currency_code: str) -> float | None:
    """USD per 1 unit of currency (aligned with Yahoo XXXUSD=X spot semantics)."""
    code = _CCY_API_ALIAS.get(currency_code.upper(), currency_code.upper())
    bulk = get_bulk_usd_per_unit()
    if code == "USD":
        return 1.0
    v = bulk.get(code)
    if v is not None and v > 0:
        return round(float(v), 8)
    alt = _CCY_API_ALIAS.get(code)
    if alt:
        v2 = bulk.get(alt)
        if v2 is not None and v2 > 0:
            return round(float(v2), 8)
    return None


def _fallback_dict(currency_code: str) -> dict:
    return {
        "currency_code": currency_code,
        "current_rate_vs_usd": 0.0,
        "roc_7d": 0.0,
        "roc_30d": 0.0,
        "volatility_annualized": 0.0,
        "rsi_14": 50.0,
        "volume_spike": False,
        "fx_stress_score": 50.0,
    }


def _build_from_ohlcv(df: pd.DataFrame, currency_code: str) -> dict:
    if df is None or df.empty or len(df) < 5:
        raise ValueError("Insufficient rows")
    if "Close" not in df.columns:
        raise ValueError("No Close column")
    close = _as_1d_series(df["Close"])
    if "Volume" in df.columns:
        volume = _as_1d_series(df["Volume"])
    else:
        volume = close * 0.0
    current = float(close.iloc[-1])
    prev_7 = float(close.iloc[-8]) if len(close) > 8 else float(close.iloc[0])
    prev_30 = float(close.iloc[0])
    roc_7d = ((current - prev_7) / prev_7) * 100 if prev_7 else 0.0
    roc_30d = ((current - prev_30) / prev_30) * 100 if prev_30 else 0.0
    returns = close.pct_change().dropna()
    volatility = float(returns.std() * np.sqrt(252))
    rsi_14 = _compute_rsi(close, period=14)
    avg_volume = float(volume.tail(30).mean()) if len(volume) else 0.0
    last_v = float(volume.iloc[-1]) if len(volume) else 0.0
    volume_spike = bool(last_v > (2 * avg_volume)) if avg_volume > 0 else False
    fx_stress = min(abs(roc_7d) * 8, 40) + min(volatility * 2, 30) + (20 if rsi_14 < 30 else 0) + (10 if volume_spike else 0)
    fx_stress = min(fx_stress, 100)
    return {
        "currency_code": currency_code,
        "current_rate_vs_usd": round(current, 6),
        "roc_7d": round(float(roc_7d), 2),
        "roc_30d": round(float(roc_30d), 2),
        "volatility_annualized": round(volatility, 3),
        "rsi_14": round(rsi_14, 2),
        "volume_spike": volume_spike,
        "fx_stress_score": round(float(fx_stress), 2),
    }


def fetch_fx_data(yahoo_pair: str, currency_code: str) -> dict:
    if not yahoo_pair:
        out = _fallback_dict(currency_code)
        spot = _spot_usd_free_api(currency_code)
        if spot:
            out["current_rate_vs_usd"] = round(spot, 6)
        return out
    last_err: Exception | None = None
    # Primary: batch download (often multi-column Close for single ticker in newer yfinance)
    try:
        df = yf.download(yahoo_pair, period="30d", interval="1d", progress=False, auto_adjust=True, threads=False)
        return _build_from_ohlcv(df, currency_code)
    except Exception as e:
        last_err = e
    # Fallback: Ticker.history — cleaner schema for FX pairs
    try:
        t = yf.Ticker(yahoo_pair)
        df = t.history(period="30d", interval="1d", auto_adjust=True)
        return _build_from_ohlcv(df, currency_code)
    except Exception as e:
        last_err = e
    _ = last_err
    # Yahoo blocked / parse errors — spot from open.er-api.com (free, no key)
    base = _fallback_dict(currency_code)
    spot = _spot_usd_free_api(currency_code)
    if spot:
        base["current_rate_vs_usd"] = round(spot, 6)
    return base
