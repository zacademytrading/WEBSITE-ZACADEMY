"""
Trading Analysis Service - Integrated from bot.py
Menggunakan metodologi profesional: FVG, Wyckoff, Order Block, RSI Divergence, dll
"""

import pandas as pd
import numpy as np
import requests
from datetime import datetime, timedelta
from typing import Optional, Dict, List, Tuple
import time

from ta.trend import EMAIndicator, MACD, ADXIndicator
from ta.momentum import RSIIndicator, StochasticOscillator
from ta.volatility import AverageTrueRange, BollingerBands

from app.core.config import settings


class TradingAnalysisEngine:
    """Professional Trading Analysis Engine"""
    
    def __init__(self):
        self.symbol = settings.SYMBOL
        self.api_keys = settings.TWELVE_DATA_KEYS
        self.cache = {}
        self.cache_expiry = 30  # seconds
        
    # ==================== DATA FETCHING ====================
    
    def fetch_data(self, interval: str) -> Optional[pd.DataFrame]:
        """Fetch OHLCV data dari Twelve Data API dengan failover"""
        now = datetime.utcnow().timestamp()
        
        # Check cache
        if interval in self.cache:
            cached_time, cached_df = self.cache[interval]
            if now - cached_time < self.cache_expiry:
                return cached_df
        
        interval_map = {
            "5min": "5min",
            "15min": "15min", 
            "1h": "1h",
            "4h": "4h",
            "1day": "1day",
            "1week": "1week"
        }
        
        resolution = interval_map.get(interval)
        if not resolution:
            return None
        
        # Try each API key
        for api_key in self.api_keys:
            try:
                url = f"https://api.twelvedata.com/time_series"
                params = {
                    "symbol": self.symbol,
                    "interval": resolution,
                    "outputsize": 500,
                    "apikey": api_key
                }
                
                response = requests.get(url, params=params, timeout=10)
                data = response.json()
                
                if "data" in data and isinstance(data["data"], list):
                    df = pd.DataFrame(data["data"])
                    df["datetime"] = pd.to_datetime(df["datetime"])
                    df = df.sort_values("datetime")
                    
                    # Convert to float
                    for col in ["open", "high", "low", "close", "volume"]:
                        df[col] = pd.to_numeric(df[col], errors="coerce")
                    
                    # Cache it
                    self.cache[interval] = (now, df)
                    return df
                    
            except Exception as e:
                print(f"[API Error] {api_key[:8]}... - {e}")
                continue
        
        return None
    
    def get_current_price(self) -> Optional[float]:
        """Get real-time price"""
        try:
            url = f"https://api.twelvedata.com/price"
            params = {
                "symbol": self.symbol,
                "apikey": self.api_keys[0]
            }
            response = requests.get(url, params=params, timeout=5)
            data = response.json()
            if "price" in data:
                return float(data["price"])
        except Exception as e:
            print(f"[ERROR] get_current_price: {e}")
        return None
    
    # ==================== TECHNICAL INDICATORS ====================
    
    @staticmethod
    def detect_fvg(df: pd.DataFrame) -> Optional[Dict]:
        """
        Fair Value Gap Detection - Unmitigated market inefficiency
        Bullish FVG: low[i] > high[i-2]
        Bearish FVG: high[i] < low[i-2]
        """
        if len(df) < 3:
            return None
        
        fvg_list = []
        for i in range(2, len(df)):
            # Bullish FVG
            if df["low"].iloc[i] > df["high"].iloc[i-2]:
                fvg_list.append({
                    "type": "BULLISH",
                    "level_low": df["low"].iloc[i],
                    "level_high": df["high"].iloc[i-2],
                    "candle_index": i,
                    "timestamp": df["datetime"].iloc[i] if "datetime" in df else None
                })
            # Bearish FVG
            elif df["high"].iloc[i] < df["low"].iloc[i-2]:
                fvg_list.append({
                    "type": "BEARISH",
                    "level_low": df["low"].iloc[i-2],
                    "level_high": df["high"].iloc[i],
                    "candle_index": i,
                    "timestamp": df["datetime"].iloc[i] if "datetime" in df else None
                })
        
        return fvg_list[-1] if fvg_list else None
    
    @staticmethod
    def detect_order_block(df: pd.DataFrame, lookback: int = 15) -> Optional[Dict]:
        """
        Order Block Detection - High volume institutional zones
        """
        if len(df) < lookback:
            return None
        
        recent = df.iloc[-lookback:]
        avg_volume = recent["volume"].mean()
        
        ob_candidates = []
        for i in range(1, len(recent)):
            if recent["volume"].iloc[i] > avg_volume * 1.5:
                candle_body = abs(recent["close"].iloc[i] - recent["open"].iloc[i])
                if candle_body > recent["close"].iloc[i] * 0.001:
                    ob_candidates.append({
                        "type": "ORDER_BLOCK",
                        "level_high": recent["high"].iloc[i],
                        "level_low": recent["low"].iloc[i],
                        "volume": recent["volume"].iloc[i],
                        "volume_ratio": recent["volume"].iloc[i] / avg_volume,
                        "candle_index": -(len(recent) - i)
                    })
        
        return ob_candidates[-1] if ob_candidates else None
    
    @staticmethod
    def detect_rsi_divergence(df: pd.DataFrame, period: int = 14) -> Optional[Dict]:
        """
        RSI Divergence Detection
        Bullish: lower low in price but higher in RSI
        Bearish: higher high in price but lower in RSI
        """
        if len(df) < 30:
            return None
        
        rsi = RSIIndicator(df["close"], period).rsi()
        
        divergences = []
        for i in range(5, len(df)-2):
            # Bullish divergence
            if df["low"].iloc[i-5] > df["low"].iloc[i] and rsi.iloc[i-5] < rsi.iloc[i]:
                divergences.append({
                    "type": "BULLISH_DIVERGENCE",
                    "strength": "HIGH",
                    "price_level": df["low"].iloc[i],
                    "rsi_level": rsi.iloc[i]
                })
            # Bearish divergence
            elif df["high"].iloc[i-5] < df["high"].iloc[i] and rsi.iloc[i-5] > rsi.iloc[i]:
                divergences.append({
                    "type": "BEARISH_DIVERGENCE",
                    "strength": "HIGH",
                    "price_level": df["high"].iloc[i],
                    "rsi_level": rsi.iloc[i]
                })
        
        return divergences[-1] if divergences else None
    
    @staticmethod
    def detect_engulfing(df: pd.DataFrame) -> Optional[str]:
        """Engulfing Pattern Detection"""
        if len(df) < 2:
            return None
        
        curr_open = df["open"].iloc[-1]
        curr_close = df["close"].iloc[-1]
        curr_body = abs(curr_open - curr_close)
        
        prev_open = df["open"].iloc[-2]
        prev_close = df["close"].iloc[-2]
        prev_body = abs(prev_open - prev_close)
        
        if (curr_close > curr_open and curr_open < prev_close and 
            curr_close > prev_open and curr_body > prev_body):
            return "BULLISH_ENGULFING"
        elif (curr_close < curr_open and curr_open > prev_close and 
              curr_close < prev_open and curr_body > prev_body):
            return "BEARISH_ENGULFING"
        
        return None
    
    @staticmethod
    def calculate_pivot_points(high: float, low: float, close: float) -> Dict:
        """Calculate Pivot Points"""
        pivot = (high + low + close) / 3
        r1 = 2 * pivot - low
        r2 = pivot + (high - low)
        s1 = 2 * pivot - high
        s2 = pivot - (high - low)
        return {"pivot": pivot, "r1": r1, "r2": r2, "s1": s1, "s2": s2}
    
    @staticmethod
    def calculate_fib_levels(swing_high: float, swing_low: float) -> Dict:
        """Calculate Fibonacci Levels"""
        diff = swing_high - swing_low
        return {
            "0%": swing_low,
            "23.6%": swing_low + 0.236 * diff,
            "38.2%": swing_low + 0.382 * diff,
            "50%": swing_low + 0.5 * diff,
            "61.8%": swing_low + 0.618 * diff,
            "78.6%": swing_low + 0.786 * diff,
            "100%": swing_high
        }
    
    # ==================== SCALP ANALYSIS (M5) ====================
    
    def analyze_scalp(self) -> Optional[Dict]:
        """
        Scalp Analysis - M5 + M15 + H1 Multi-timeframe
        Pro grade signal analysis
        """
        df5 = self.fetch_data("5min")
        df15 = self.fetch_data("15min")
        df1h = self.fetch_data("1h")
        
        if df5 is None or df15 is None or df1h is None:
            return None
        
        # ===== H1 BIAS (Macro Filter) =====
        df1h["ema50"] = EMAIndicator(df1h["close"], 50).ema_indicator()
        df1h["ema200"] = EMAIndicator(df1h["close"], 200).ema_indicator()
        
        h1_trend = "BULLISH" if df1h["close"].iloc[-1] > df1h["ema50"].iloc[-1] else "BEARISH"
        
        # ===== M5 INDICATORS =====
        df5["ema9"] = EMAIndicator(df5["close"], 9).ema_indicator()
        df5["ema21"] = EMAIndicator(df5["close"], 21).ema_indicator()
        df5["ema50"] = EMAIndicator(df5["close"], 50).ema_indicator()
        df5["rsi"] = RSIIndicator(df5["close"], 14).rsi()
        
        macd = MACD(df5["close"])
        df5["macd"] = macd.macd()
        df5["macd_signal"] = macd.macd_signal()
        df5["macd_hist"] = macd.macd_diff()
        
        atr = AverageTrueRange(df5["high"], df5["low"], df5["close"], window=14)
        df5["atr"] = atr.average_true_range()
        
        adx = ADXIndicator(df5["high"], df5["low"], df5["close"], window=14)
        df5["adx"] = adx.adx()
        
        boll = BollingerBands(df5["close"], window=20, window_dev=2)
        df5["bb_mid"] = boll.bollinger_mavg()
        df5["bb_high"] = boll.bollinger_hband()
        df5["bb_low"] = boll.bollinger_lband()
        
        # ===== CURRENT VALUES =====
        price = df5["close"].iloc[-1]
        rsi = df5["rsi"].iloc[-1]
        atr_val = df5["atr"].iloc[-1]
        adx_val = df5["adx"].iloc[-1]
        bb_low = df5["bb_low"].iloc[-1]
        bb_high = df5["bb_high"].iloc[-1]
        
        # ===== PROFESSIONAL DETECTIONS =====
        fvg = self.detect_fvg(df5)
        ob = self.detect_order_block(df5)
        rsi_div = self.detect_rsi_divergence(df5)
        engulfing = self.detect_engulfing(df5)
        
        # ===== MARKET TYPE DETECTION =====
        if adx_val < 20:
            market_type = "SIDEWAYS"
        else:
            market_type = "BULLISH" if df5["close"].iloc[-1] > df5["ema50"].iloc[-1] else "BEARISH"
        
        # ===== ENTRY LOGIC =====
        direction = "WAIT"
        score = 0
        reasons = []
        sl = tp1 = tp2 = 0
        rr = 0
        
        if market_type == "BULLISH":
            # FVG Pullback Entry
            if fvg and fvg["type"] == "BULLISH":
                score += 25
                reasons.append(f"✓ Bullish FVG at {fvg['level_low']:.2f}")
            
            # Order Block
            if ob:
                score += 20
                reasons.append(f"✓ Order Block {ob['volume_ratio']:.1f}x volume")
            
            # RSI Divergence
            if rsi_div and rsi_div["type"] == "BULLISH_DIVERGENCE":
                score += 20
                reasons.append("✓ Bullish RSI Divergence")
            
            # Engulfing
            if engulfing == "BULLISH_ENGULFING":
                score += 15
                reasons.append("✓ Bullish Engulfing Pattern")
            
            # EMA Alignment
            if df5["close"].iloc[-1] > df5["ema9"].iloc[-1] > df5["ema21"].iloc[-1]:
                score += 10
                reasons.append("✓ EMA Alignment (9>21>50)")
            
            # RSI Confirmation
            if 30 < rsi < 70:
                score += 5
                reasons.append(f"✓ RSI Confirmation ({rsi:.1f})")
            
            if score >= 60:
                direction = "BUY"
                sl = price - atr_val * 1.5
                tp1 = price + atr_val * 2.0
                tp2 = price + atr_val * 3.5
                rr = (tp2 - price) / (price - sl) if (price - sl) > 0 else 0
        
        elif market_type == "BEARISH":
            # Inverse logic for BEARISH
            if fvg and fvg["type"] == "BEARISH":
                score += 25
                reasons.append(f"✓ Bearish FVG at {fvg['level_high']:.2f}")
            
            if ob:
                score += 20
                reasons.append(f"✓ Order Block {ob['volume_ratio']:.1f}x volume")
            
            if rsi_div and rsi_div["type"] == "BEARISH_DIVERGENCE":
                score += 20
                reasons.append("✓ Bearish RSI Divergence")
            
            if engulfing == "BEARISH_ENGULFING":
                score += 15
                reasons.append("✓ Bearish Engulfing Pattern")
            
            if df5["close"].iloc[-1] < df5["ema9"].iloc[-1] < df5["ema21"].iloc[-1]:
                score += 10
                reasons.append("✓ EMA Alignment (9<21<50)")
            
            if 30 < rsi < 70:
                score += 5
                reasons.append(f"✓ RSI Confirmation ({rsi:.1f})")
            
            if score >= 60:
                direction = "SELL"
                sl = price + atr_val * 1.5
                tp1 = price - atr_val * 2.0
                tp2 = price - atr_val * 3.5
                rr = (price - tp2) / (sl - price) if (sl - price) > 0 else 0
        
        else:  # SIDEWAYS
            if price <= bb_low + atr_val * 0.2 and rsi < 30:
                direction = "BUY"
                score = 50
                reasons.append("✓ Support + Oversold RSI")
                sl = price - atr_val
                tp1 = price + atr_val * 1.5
                tp2 = price + atr_val * 2.5
                rr = (tp2 - price) / (price - sl) if (price - sl) > 0 else 0
            
            elif price >= bb_high - atr_val * 0.2 and rsi > 70:
                direction = "SELL"
                score = 50
                reasons.append("✓ Resistance + Overbought RSI")
                sl = price + atr_val
                tp1 = price - atr_val * 1.5
                tp2 = price - atr_val * 2.5
                rr = (price - tp2) / (sl - price) if (sl - price) > 0 else 0
        
        # ===== GRADE =====
        if score >= 85:
            grade = "A+"
        elif score >= 70:
            grade = "A"
        elif score >= 55:
            grade = "B"
        else:
            grade = "C"
        
        return {
            "price": round(price, 2),
            "direction": direction,
            "sl": round(sl, 2) if sl else 0,
            "tp1": round(tp1, 2) if tp1 else 0,
            "tp2": round(tp2, 2) if tp2 else 0,
            "confidence": min(95, score),
            "reasons": reasons,
            "grade": grade,
            "timeframe": "M5",
            "rr": round(rr, 2),
            "strategy": "FVG/OB/RSI",
            "market_bias": market_type,
            "atr": round(atr_val, 2),
            "rsi": round(rsi, 1),
            "adx": round(adx_val, 1)
        }
    
    # ==================== SWING ANALYSIS (H4/H1) ====================
    
    def analyze_swing(self) -> Optional[Dict]:
        """
        Swing Analysis - H4 + H1 + Daily Multi-timeframe
        Professional institutional-grade analysis
        """
        df_h4 = self.fetch_data("4h")
        df_h1 = self.fetch_data("1h")
        df_daily = self.fetch_data("1day")
        
        if df_h4 is None or df_h1 is None or df_daily is None:
            return None
        
        # ===== H4 BIAS (Macro Filter) =====
        df_h4["ema50"] = EMAIndicator(df_h4["close"], 50).ema_indicator()
        df_h4["ema200"] = EMAIndicator(df_h4["close"], 200).ema_indicator()
        
        if df_h4["close"].iloc[-1] > df_h4["ema50"].iloc[-1] > df_h4["ema200"].iloc[-1]:
            h4_bias = "BULLISH"
        elif df_h4["close"].iloc[-1] < df_h4["ema50"].iloc[-1] < df_h4["ema200"].iloc[-1]:
            h4_bias = "BEARISH"
        else:
            h4_bias = "NEUTRAL"
        
        # ===== H1 INDICATORS =====
        df_h1["ema21"] = EMAIndicator(df_h1["close"], 21).ema_indicator()
        df_h1["ema50"] = EMAIndicator(df_h1["close"], 50).ema_indicator()
        df_h1["ema200"] = EMAIndicator(df_h1["close"], 200).ema_indicator()
        df_h1["rsi"] = RSIIndicator(df_h1["close"], 14).rsi()
        
        macd = MACD(df_h1["close"])
        df_h1["macd"] = macd.macd()
        df_h1["macd_signal"] = macd.macd_signal()
        
        atr = AverageTrueRange(df_h1["high"], df_h1["low"], df_h1["close"], window=14)
        df_h1["atr"] = atr.average_true_range()
        
        adx = ADXIndicator(df_h1["high"], df_h1["low"], df_h1["close"], window=14)
        df_h1["adx"] = adx.adx()
        
        boll = BollingerBands(df_h1["close"], window=20, window_dev=2)
        df_h1["bb_mid"] = boll.bollinger_mavg()
        df_h1["bb_high"] = boll.bollinger_hband()
        df_h1["bb_low"] = boll.bollinger_lband()
        
        # ===== CURRENT VALUES =====
        price = df_h1["close"].iloc[-1]
        rsi = df_h1["rsi"].iloc[-1]
        atr_val = df_h1["atr"].iloc[-1]
        adx_val = df_h1["adx"].iloc[-1]
        
        # ===== PROFESSIONAL DETECTIONS =====
        fvg_h1 = self.detect_fvg(df_h1)
        ob_h1 = self.detect_order_block(df_h1)
        rsi_div_h1 = self.detect_rsi_divergence(df_h1)
        
        # ===== DAILY LEVELS =====
        last_daily = df_daily.iloc[-1]
        daily_pivots = self.calculate_pivot_points(
            last_daily["high"], 
            last_daily["low"], 
            last_daily["close"]
        )
        
        # ===== MARKET MODE =====
        if adx_val < 18:
            market_mode = "SIDEWAYS"
        elif h4_bias != "NEUTRAL":
            market_mode = h4_bias
        else:
            market_mode = "NEUTRAL"
        
        # ===== ENTRY LOGIC =====
        direction = "WAIT"
        score = 0
        reasons = []
        sl = tp1 = tp2 = 0
        rr = 0
        limit_zone = None
        
        if market_mode == "BULLISH":
            score += 30
            reasons.append("✓ H4 Bullish Structure")
            
            if fvg_h1 and fvg_h1["type"] == "BULLISH":
                score += 25
                reasons.append(f"✓ Bullish FVG at {fvg_h1['level_low']:.2f}")
                limit_zone = f"{fvg_h1['level_high']:.2f} - {fvg_h1['level_low']:.2f}"
            
            if ob_h1:
                score += 15
                reasons.append("✓ Order Block Confluence")
            
            if rsi_div_h1 and rsi_div_h1["type"] == "BULLISH_DIVERGENCE":
                score += 15
                reasons.append("✓ H1 Bullish Divergence")
            
            if price > daily_pivots["pivot"]:
                score += 5
                reasons.append("✓ Above Daily Pivot")
            
            if score >= 65:
                direction = "BUY"
                sl = price - atr_val * 2.0
                tp1 = price + atr_val * 2.5
                tp2 = price + atr_val * 4.5
                rr = (tp2 - price) / (price - sl) if (price - sl) > 0 else 0
        
        elif market_mode == "BEARISH":
            score += 30
            reasons.append("✓ H4 Bearish Structure")
            
            if fvg_h1 and fvg_h1["type"] == "BEARISH":
                score += 25
                reasons.append(f"✓ Bearish FVG at {fvg_h1['level_high']:.2f}")
                limit_zone = f"{fvg_h1['level_low']:.2f} - {fvg_h1['level_high']:.2f}"
            
            if ob_h1:
                score += 15
                reasons.append("✓ Order Block Confluence")
            
            if rsi_div_h1 and rsi_div_h1["type"] == "BEARISH_DIVERGENCE":
                score += 15
                reasons.append("✓ H1 Bearish Divergence")
            
            if price < daily_pivots["pivot"]:
                score += 5
                reasons.append("✓ Below Daily Pivot")
            
            if score >= 65:
                direction = "SELL"
                sl = price + atr_val * 2.0
                tp1 = price - atr_val * 2.5
                tp2 = price - atr_val * 4.5
                rr = (price - tp2) / (sl - price) if (sl - price) > 0 else 0
        
        # ===== GRADE =====
        if score >= 85:
            grade = "A+"
        elif score >= 70:
            grade = "A"
        elif score >= 55:
            grade = "B"
        else:
            grade = "C"
        
        return {
            "price": round(price, 2),
            "direction": direction,
            "sl": round(sl, 2) if sl else 0,
            "tp1": round(tp1, 2) if tp1 else 0,
            "tp2": round(tp2, 2) if tp2 else 0,
            "confidence": min(95, score),
            "reasons": reasons,
            "grade": grade,
            "timeframe": "H4/H1",
            "rr": round(rr, 2),
            "strategy": "Institutional",
            "market_bias": market_mode,
            "limit_zone": limit_zone,
            "daily_pivots": {k: round(v, 2) for k, v in daily_pivots.items()},
            "atr": round(atr_val, 2),
            "rsi": round(rsi, 1),
            "adx": round(adx_val, 1)
        }
    
    # ==================== PRO ANALYSIS ===================
    
    def analyze_pro(self) -> Optional[Dict]:
        """Combined PRO analysis - Swing + Scalp"""
        swing = self.analyze_swing()
        scalp = self.analyze_scalp()
        
        if not swing or not scalp:
            return None
        
        return {
            "swing": swing,
            "scalp": scalp,
            "recommendation": self._get_recommendation(swing, scalp),
            "timestamp": datetime.utcnow().isoformat()
        }
    
    @staticmethod
    def _get_recommendation(swing: Dict, scalp: Dict) -> str:
        """Generate trading recommendation based on alignment"""
        if swing["direction"] == scalp["direction"] and swing["direction"] != "WAIT":
            confidence = min(swing["confidence"], scalp["confidence"])
            if confidence >= 80:
                return f"🟢 STRONG {swing['direction']} - Excellent alignment"
            elif confidence >= 70:
                return f"🟢 {swing['direction']} - Good alignment"
            else:
                return f"🟡 {swing['direction']} - Weak alignment"
        elif swing["direction"] == "WAIT" or scalp["direction"] == "WAIT":
            return "⏳ WAIT - Insufficient confluence"
        else:
            return "❌ CONFLICT - No alignment, skip trade"


# Initialize engine
trading_engine = TradingAnalysisEngine()
