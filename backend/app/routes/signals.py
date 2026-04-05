"""Signal Analysis Endpoints"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import Optional, List

from app.core.auth import decode_access_token
from app.core.database import get_db
from app.models.database import User, Signal
from app.models.schemas import SignalResponse, ProAnalysisResponse, SignalAnalysis
from app.services.trading_engine import trading_engine

router = APIRouter(prefix="/api/signals", tags=["signals"])


def get_current_user(token: str, db: Session = Depends(get_db)) -> User:
    """Get current authenticated user"""
    user_id = decode_access_token(token)
    
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token"
        )
    
    user = db.query(User).filter(User.id == user_id).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return user


@router.get("/analyze/scalp", response_model=SignalAnalysis)
async def get_scalp_signal(
    token: str = Query(...),
    db: Session = Depends(get_db)
):
    """
    Get scalp analysis (M5 timeframe)
    FREE tier access
    """
    user = get_current_user(token, db)
    
    analysis = trading_engine.analyze_scalp()
    
    if not analysis:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Market data unavailable"
        )
    
    # Save to database
    signal = Signal(
        user_id=user.id,
        symbol="XAU/USD",
        direction=analysis["direction"],
        strategy=analysis["strategy"],
        timeframe=analysis["timeframe"],
        entry_price=analysis["price"],
        stop_loss=analysis["sl"],
        take_profit_1=analysis["tp1"],
        take_profit_2=analysis["tp2"],
        confidence=analysis["confidence"],
        grade=analysis["grade"],
        risk_reward=analysis["rr"],
        market_bias=analysis["market_bias"],
        reasons=analysis["reasons"],
        analysis_data=analysis,
        status="ACTIVE"
    )
    
    db.add(signal)
    db.commit()
    
    return analysis


@router.get("/analyze/swing", response_model=SignalAnalysis)
async def get_swing_signal(
    token: str = Query(...),
    db: Session = Depends(get_db)
):
    """
    Get swing analysis (H4/H1 timeframe)
    PRO tier access
    """
    user = get_current_user(token, db)
    
    # Check if user has PRO plan
    if user.plan != "PRO":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Swing analysis requires PRO plan"
        )
    
    analysis = trading_engine.analyze_swing()
    
    if not analysis:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Market data unavailable"
        )
    
    # Save to database
    signal = Signal(
        user_id=user.id,
        symbol="XAU/USD",
        direction=analysis["direction"],
        strategy=analysis["strategy"],
        timeframe=analysis["timeframe"],
        entry_price=analysis["price"],
        stop_loss=analysis["sl"],
        take_profit_1=analysis["tp1"],
        take_profit_2=analysis["tp2"],
        confidence=analysis["confidence"],
        grade=analysis["grade"],
        risk_reward=analysis["rr"],
        market_bias=analysis["market_bias"],
        reasons=analysis["reasons"],
        analysis_data=analysis,
        status="ACTIVE"
    )
    
    db.add(signal)
    db.commit()
    
    return analysis


@router.get("/analyze/pro", response_model=ProAnalysisResponse)
async def get_pro_analysis(
    token: str = Query(...),
    db: Session = Depends(get_db)
):
    """
    Get PRO analysis (Swing + Scalp combined)
    PRO tier only - Institutional grade analysis
    """
    user = get_current_user(token, db)
    
    # Check if user has PRO plan
    if user.plan != "PRO":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="PRO analysis requires PRO plan"
        )
    
    analysis = trading_engine.analyze_pro()
    
    if not analysis:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Market data unavailable"
        )
    
    # Get live price
    current_price = trading_engine.get_current_price()
    
    # Save swing signal
    swing = analysis["swing"]
    signal_swing = Signal(
        user_id=user.id,
        symbol="XAU/USD",
        direction=swing["direction"],
        strategy="SWING",
        timeframe=swing["timeframe"],
        entry_price=swing["price"],
        stop_loss=swing["sl"],
        take_profit_1=swing["tp1"],
        take_profit_2=swing["tp2"],
        confidence=swing["confidence"],
        grade=swing["grade"],
        risk_reward=swing["rr"],
        market_bias=swing["market_bias"],
        reasons=swing["reasons"],
        analysis_data=swing,
        status="ACTIVE"
    )
    
    # Save scalp signal
    scalp = analysis["scalp"]
    signal_scalp = Signal(
        user_id=user.id,
        symbol="XAU/USD",
        direction=scalp["direction"],
        strategy="SCALP",
        timeframe=scalp["timeframe"],
        entry_price=scalp["price"],
        stop_loss=scalp["sl"],
        take_profit_1=scalp["tp1"],
        take_profit_2=scalp["tp2"],
        confidence=scalp["confidence"],
        grade=scalp["grade"],
        risk_reward=scalp["rr"],
        market_bias=scalp["market_bias"],
        reasons=scalp["reasons"],
        analysis_data=scalp,
        status="ACTIVE"
    )
    
    db.add(signal_swing)
    db.add(signal_scalp)
    db.commit()
    
    return ProAnalysisResponse(
        swing=analysis["swing"],
        scalp=analysis["scalp"],
        recommendation=analysis["recommendation"],
        current_price=current_price,
        timestamp=analysis["timestamp"]
    )


@router.get("/history", response_model=List[SignalResponse])
async def get_signal_history(
    token: str = Query(...),
    limit: int = Query(50, ge=1, le=100),
    skip: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    """Get user's signal history"""
    user = get_current_user(token, db)
    
    signals = db.query(Signal).filter(
        Signal.user_id == user.id
    ).order_by(Signal.created_at.desc()).offset(skip).limit(limit).all()
    
    return signals


@router.get("/stats")
async def get_signal_stats(
    token: str = Query(...),
    days: int = Query(30, ge=1, le=365),
    db: Session = Depends(get_db)
):
    """Get signal statistics"""
    user = get_current_user(token, db)
    
    cutoff_date = datetime.utcnow() - timedelta(days=days)
    
    signals = db.query(Signal).filter(
        Signal.user_id == user.id,
        Signal.created_at >= cutoff_date
    ).all()
    
    total_signals = len(signals)
    buy_signals = len([s for s in signals if s.direction == "BUY"])
    sell_signals = len([s for s in signals if s.direction == "SELL"])
    wait_signals = len([s for s in signals if s.direction == "WAIT"])
    
    avg_confidence = sum([s.confidence for s in signals]) / total_signals if total_signals > 0 else 0
    avg_rr = sum([s.risk_reward for s in signals]) / total_signals if total_signals > 0 else 0
    
    grade_distribution = {
        "A+": len([s for s in signals if s.grade == "A+"]),
        "A": len([s for s in signals if s.grade == "A"]),
        "B": len([s for s in signals if s.grade == "B"]),
        "C": len([s for s in signals if s.grade == "C"]),
    }
    
    return {
        "total_signals": total_signals,
        "buy_signals": buy_signals,
        "sell_signals": sell_signals,
        "wait_signals": wait_signals,
        "avg_confidence": round(avg_confidence, 2),
        "avg_risk_reward": round(avg_rr, 2),
        "grade_distribution": grade_distribution,
        "period_days": days
    }
