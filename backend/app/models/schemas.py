"""Pydantic Schemas for API"""

from pydantic import BaseModel, EmailStr
from typing import Optional, List, Dict, Any
from datetime import datetime


# ==================== AUTH SCHEMAS ====================

class UserRegister(BaseModel):
    email: EmailStr
    username: str
    password: str
    full_name: Optional[str] = None


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: str
    email: str
    username: str
    full_name: Optional[str]
    plan: str
    expiry_date: Optional[datetime]
    created_at: datetime
    
    class Config:
        from_attributes = True


# ==================== SIGNAL SCHEMAS ====================

class SignalAnalysis(BaseModel):
    price: float
    direction: str  # BUY, SELL, WAIT
    sl: float
    tp1: float
    tp2: float
    confidence: float
    reasons: List[str]
    grade: str
    timeframe: str
    rr: float
    strategy: str
    market_bias: str
    atr: float
    rsi: float
    adx: float


class SignalResponse(BaseModel):
    id: str
    user_id: str
    symbol: str
    direction: str
    strategy: str
    timeframe: str
    entry_price: float
    stop_loss: float
    take_profit_1: float
    take_profit_2: float
    confidence: float
    grade: str
    risk_reward: float
    reasons: List[str]
    status: str
    created_at: datetime
    
    class Config:
        from_attributes = True


class ProAnalysisResponse(BaseModel):
    """PRO Analysis Response - Swing + Scalp + Recommendation"""
    swing: Dict[str, Any]
    scalp: Dict[str, Any]
    recommendation: str
    current_price: Optional[float]
    timestamp: str


# ==================== TRADE SCHEMAS ====================

class TradeCreate(BaseModel):
    symbol: str
    direction: str
    entry_price: float
    stop_loss: float
    take_profit_1: float
    take_profit_2: float
    quantity: float
    risk_amount: float


class TradeResponse(BaseModel):
    id: str
    user_id: str
    symbol: str
    direction: str
    entry_price: float
    status: str
    opened_at: datetime
    
    class Config:
        from_attributes = True


# ==================== MARKET DATA SCHEMAS ====================

class PriceData(BaseModel):
    symbol: str
    current_price: float
    timestamp: datetime


class CandleData(BaseModel):
    time: datetime
    open: float
    high: float
    low: float
    close: float
    volume: float


class ChartData(BaseModel):
    symbol: str
    timeframe: str
    candles: List[CandleData]
    last_update: datetime


# ==================== PREFERENCES SCHEMAS ====================

class UserPreferences(BaseModel):
    theme: Optional[str] = "dark"
    notifications_enabled: Optional[bool] = True
    email_alerts: Optional[bool] = True
    preferred_timeframe: Optional[str] = "M5"
    risk_per_trade: Optional[float] = 1.0  # percent


class PreferencesResponse(BaseModel):
    user_id: str
    preferences: UserPreferences
    updated_at: datetime
