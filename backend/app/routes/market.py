"""Market Data Endpoints"""

from fastapi import APIRouter, Query, HTTPException, status
from typing import List
from datetime import datetime

from app.models.schemas import PriceData, CandleData, ChartData
from app.services.trading_engine import trading_engine

router = APIRouter(prefix="/api/market", tags=["market"])


@router.get("/price", response_model=PriceData)
async def get_current_price():
    """Get current XAU/USD price"""
    price = trading_engine.get_current_price()
    
    if price is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Unable to fetch price data"
        )
    
    return {
        "symbol": "XAU/USD",
        "current_price": price,
        "timestamp": datetime.utcnow()
    }


@router.get("/chart", response_model=ChartData)
async def get_chart_data(
    timeframe: str = Query("1h", regex="^(5min|15min|1h|4h|1day|1week)$")
):
    """Get chart data (OHLCV candles)"""
    df = trading_engine.fetch_data(timeframe)
    
    if df is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Unable to fetch chart data"
        )
    
    candles = []
    for _, row in df.iterrows():
        candles.append({
            "time": row.get("datetime", datetime.utcnow()),
            "open": float(row["open"]),
            "high": float(row["high"]),
            "low": float(row["low"]),
            "close": float(row["close"]),
            "volume": float(row["volume"])
        })
    
    return {
        "symbol": "XAU/USD",
        "timeframe": timeframe,
        "candles": candles,
        "last_update": datetime.utcnow()
    }


@router.get("/liquidity-zones")
async def get_liquidity_zones(
    timeframe: str = Query("1h", regex="^(1h|4h|1day)$"),
    lookback: int = Query(50, ge=20, le=100)
):
    """
    Get SMC Liquidity Zones
    Shows institutional accumulation and distribution areas
    """
    df = trading_engine.fetch_data(timeframe)
    
    if df is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Unable to fetch data"
        )
    
    recent = df.iloc[-lookback:] if len(df) >= lookback else df
    highs = recent["high"]
    lows = recent["low"]
    volumes = recent["volume"]
    
    # Find strong support zones
    support_zones = []
    resistance_zones = []
    
    avg_volume = volumes.mean()
    
    for i in range(max(0, len(recent)-20), len(recent)):
        if volumes.iloc[i] > avg_volume * 1.5:
            if lows.iloc[i] not in [z["level"] for z in support_zones]:
                support_zones.append({
                    "level": float(lows.iloc[i]),
                    "volume_ratio": float(volumes.iloc[i] / avg_volume),
                    "strength": "STRONG" if volumes.iloc[i] > avg_volume * 2 else "MODERATE"
                })
            
            if highs.iloc[i] not in [z["level"] for z in resistance_zones]:
                resistance_zones.append({
                    "level": float(highs.iloc[i]),
                    "volume_ratio": float(volumes.iloc[i] / avg_volume),
                    "strength": "STRONG" if volumes.iloc[i] > avg_volume * 2 else "MODERATE"
                })
    
    return {
        "symbol": "XAU/USD",
        "timeframe": timeframe,
        "current_price": float(recent["close"].iloc[-1]),
        "support_zones": sorted(support_zones, key=lambda x: x["level"], reverse=True)[:5],
        "resistance_zones": sorted(resistance_zones, key=lambda x: x["level"], reverse=True)[:5],
        "timestamp": datetime.utcnow()
    }


@router.get("/volume-anomalies")
async def get_volume_anomalies(
    timeframe: str = Query("1h", regex="^(5min|15min|1h|4h)$"),
    lookback: int = Query(30, ge=20, le=100)
):
    """
    Get Volume Anomalies
    Detect institutional activity and unusual volume
    """
    df = trading_engine.fetch_data(timeframe)
    
    if df is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Unable to fetch data"
        )
    
    recent = df.iloc[-lookback:] if len(df) >= lookback else df
    volumes = recent["volume"]
    closes = recent["close"]
    opens = recent["open"]
    
    avg_volume = volumes.mean()
    
    anomalies = []
    for i in range(max(0, len(recent)-5), len(recent)):
        vol = volumes.iloc[i]
        body = abs(closes.iloc[i] - opens.iloc[i])
        vol_ratio = vol / avg_volume if avg_volume > 0 else 0
        
        if vol_ratio > 2.0:
            direction = "UP" if closes.iloc[i] > opens.iloc[i] else "DOWN"
            strength = "EXTREME" if vol_ratio > 3 else "STRONG"
            
            anomalies.append({
                "candle_index": -(len(recent) - 1 - i),
                "volume_ratio": round(vol_ratio, 2),
                "direction": direction,
                "strength": strength,
                "price": float(closes.iloc[i]),
                "body_size": float(body)
            })
    
    return {
        "symbol": "XAU/USD",
        "timeframe": timeframe,
        "anomalies": anomalies,
        "average_volume": float(avg_volume),
        "timestamp": datetime.utcnow()
    }


@router.get("/technical-indicators")
async def get_technical_indicators(
    timeframe: str = Query("1h", regex="^(5min|15min|1h|4h|1day)$")
):
    """Get technical indicators for specified timeframe"""
    df = trading_engine.fetch_data(timeframe)
    
    if df is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Unable to fetch data"
        )
    
    # Calculate indicators
    from ta.trend import EMAIndicator, MACD, ADXIndicator
    from ta.momentum import RSIIndicator
    from ta.volatility import AverageTrueRange, BollingerBands
    
    df["ema9"] = EMAIndicator(df["close"], 9).ema_indicator()
    df["ema21"] = EMAIndicator(df["close"], 21).ema_indicator()
    df["ema50"] = EMAIndicator(df["close"], 50).ema_indicator()
    df["ema200"] = EMAIndicator(df["close"], 200).ema_indicator()
    
    df["rsi"] = RSIIndicator(df["close"], 14).rsi()
    
    macd = MACD(df["close"])
    df["macd"] = macd.macd()
    df["macd_signal"] = macd.macd_signal()
    df["macd_hist"] = macd.macd_diff()
    
    atr = AverageTrueRange(df["high"], df["low"], df["close"], window=14)
    df["atr"] = atr.average_true_range()
    
    adx = ADXIndicator(df["high"], df["low"], df["close"], window=14)
    df["adx"] = adx.adx()
    
    boll = BollingerBands(df["close"], window=20, window_dev=2)
    df["bb_high"] = boll.bollinger_hband()
    df["bb_mid"] = boll.bollinger_mavg()
    df["bb_low"] = boll.bollinger_lband()
    
    # Get latest values
    latest = df.iloc[-1]
    
    return {
        "symbol": "XAU/USD",
        "timeframe": timeframe,
        "price": float(latest["close"]),
        "ema": {
            "ema9": float(latest["ema9"]),
            "ema21": float(latest["ema21"]),
            "ema50": float(latest["ema50"]),
            "ema200": float(latest["ema200"])
        },
        "rsi": {
            "value": float(latest["rsi"]),
            "level": "overbought" if latest["rsi"] > 70 else "oversold" if latest["rsi"] < 30 else "neutral"
        },
        "macd": {
            "value": float(latest["macd"]),
            "signal": float(latest["macd_signal"]),
            "histogram": float(latest["macd_hist"])
        },
        "atr": float(latest["atr"]),
        "adx": float(latest["adx"]),
        "bollinger_bands": {
            "high": float(latest["bb_high"]),
            "mid": float(latest["bb_mid"]),
            "low": float(latest["bb_low"])
        },
        "timestamp": datetime.utcnow()
    }
