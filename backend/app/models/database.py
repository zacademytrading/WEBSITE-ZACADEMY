from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, Text, JSON, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid

Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    email = Column(String, unique=True, index=True)
    username = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    full_name = Column(String, nullable=True)
    
    # Plan
    plan = Column(String, default="FREE")  # FREE, PRO, ENTERPRISE
    expiry_date = Column(DateTime, nullable=True)
    is_active = Column(Boolean, default=True)
    
    # Profile
    avatar_url = Column(String, nullable=True)
    api_key = Column(String, unique=True, nullable=True, index=True)
    
    # Preferences
    preferences = Column(JSON, default={})
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    signals = relationship("Signal", back_populates="user", cascade="all, delete-orphan")
    trades = relationship("Trade", back_populates="user", cascade="all, delete-orphan")
    watchlist = relationship("Watchlist", back_populates="user", cascade="all, delete-orphan")
    

class Signal(Base):
    __tablename__ = "signals"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey("users.id"))
    
    # Signal Details
    symbol = Column(String, index=True)  # XAU/USD
    direction = Column(String)  # BUY, SELL, WAIT
    strategy = Column(String)  # FVG, WYCKOFF, ORDER_BLOCK, etc
    timeframe = Column(String)  # M5, H1, H4, DAILY
    
    # Price Levels
    entry_price = Column(Float)
    stop_loss = Column(Float)
    take_profit_1 = Column(Float)
    take_profit_2 = Column(Float)
    take_profit_3 = Column(Float, nullable=True)
    
    # Analysis
    confidence = Column(Float)  # 0-100
    grade = Column(String)  # A+, A, B, C
    risk_reward = Column(Float)
    market_bias = Column(String)  # BULLISH, BEARISH, NEUTRAL
    
    # Reasons & Data
    reasons = Column(JSON)  # List of reasons
    analysis_data = Column(JSON)  # Full analysis data
    
    # Status
    status = Column(String, default="ACTIVE")  # ACTIVE, CLOSED, CANCELLED
    is_hit_tp1 = Column(Boolean, default=False)
    is_hit_tp2 = Column(Boolean, default=False)
    is_hit_sl = Column(Boolean, default=False)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationship
    user = relationship("User", back_populates="signals")


class Trade(Base):
    __tablename__ = "trades"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey("users.id"))
    signal_id = Column(String, nullable=True)
    
    # Trade Details
    symbol = Column(String)
    direction = Column(String)  # BUY, SELL
    entry_price = Column(Float)
    exit_price = Column(Float, nullable=True)
    
    # Levels
    stop_loss = Column(Float)
    take_profit_1 = Column(Float)
    take_profit_2 = Column(Float)
    
    # Size
    quantity = Column(Float)
    risk_amount = Column(Float)
    profit_amount = Column(Float, nullable=True)
    
    # Status
    status = Column(String)  # OPEN, CLOSED, CANCELLED
    exit_reason = Column(String, nullable=True)  # TP1, TP2, SL, MANUAL
    
    # Timestamps
    opened_at = Column(DateTime, default=datetime.utcnow)
    closed_at = Column(DateTime, nullable=True)
    
    # Relationship
    user = relationship("User", back_populates="trades")


class Watchlist(Base):
    __tablename__ = "watchlist"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey("users.id"))
    
    symbol = Column(String)
    notes = Column(Text, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    user = relationship("User", back_populates="watchlist")


class CacheData(Base):
    __tablename__ = "cache_data"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    
    # Cache Key
    cache_key = Column(String, unique=True, index=True)
    
    # Data
    data = Column(JSON)
    
    # Metadata
    symbol = Column(String)
    timeframe = Column(String)
    
    # Expiry
    expires_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
