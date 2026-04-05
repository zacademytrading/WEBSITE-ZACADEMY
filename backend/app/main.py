"""
ZAcademy AI Trading Engine - Main FastAPI Application
Full-stack professional trading system
"""

from fastapi import FastAPI, WebSocket, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
import json
from datetime import datetime
import asyncio

from app.core.config import settings
from app.core.database import init_db
from app.routes import auth, signals, market
from app.services.trading_engine import trading_engine

# Initialize app
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Professional AI-powered trading signals for XAU/USD",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For development, restrict to specific domains in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router)
app.include_router(signals.router)
app.include_router(market.router)


# ==================== INIT ====================

@app.on_event("startup")
async def startup_event():
    """Initialize database on startup"""
    init_db()
    print(f"✓ {settings.APP_NAME} v{settings.APP_VERSION} started")


# ==================== HEALTH CHECK ====================

@app.get("/", tags=["health"])
async def root():
    """Root endpoint - API status"""
    return {
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running",
        "docs": "/docs",
        "symbol": settings.SYMBOL
    }


@app.get("/health", tags=["health"])
async def health_check():
    """Health check endpoint"""
    price = trading_engine.get_current_price()
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow(),
        "price_feed": "connected" if price else "disconnected",
        "current_price": price
    }


# ==================== WEBSOCKET FOR REAL-TIME STREAMING ====================

class ConnectionManager:
    def __init__(self):
        self.active_connections: list = []
    
    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
    
    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)
    
    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except:
                pass


manager = ConnectionManager()


@app.websocket("/ws/stream")
async def websocket_endpoint(websocket: WebSocket, token: str = Query(...)):
    """
    WebSocket endpoint for real-time market streaming
    Sends live price and signal updates
    """
    await manager.connect(websocket)
    
    try:
        while True:
            # Stream updates every 5 seconds
            await asyncio.sleep(5)
            
            price = trading_engine.get_current_price()
            
            if price:
                data = {
                    "type": "price_update",
                    "symbol": "XAU/USD",
                    "price": price,
                    "timestamp": datetime.utcnow().isoformat()
                }
                
                await websocket.send_json(data)
    
    except Exception as e:
        print(f"WebSocket error: {e}")
    
    finally:
        manager.disconnect(websocket)


@app.websocket("/ws/signals")
async def websocket_signals(websocket: WebSocket, token: str = Query(...)):
    """
    WebSocket endpoint for signal streaming
    Sends real-time trading updates
    """
    await manager.connect(websocket)
    
    try:
        while True:
            await asyncio.sleep(10)
            
            # Get latest signal
            scalp_signal = trading_engine.analyze_scalp()
            
            if scalp_signal:
                data = {
                    "type": "signal_update",
                    "direction": scalp_signal["direction"],
                    "grade": scalp_signal["grade"],
                    "confidence": scalp_signal["confidence"],
                    "price": scalp_signal["price"],
                    "timestamp": datetime.utcnow().isoformat()
                }
                
                await websocket.send_json(data)
    
    except Exception as e:
        print(f"WebSocket error: {e}")
    
    finally:
        manager.disconnect(websocket)


# ==================== ADMIN ENDPOINTS ====================

@app.get("/api/admin/stats", tags=["admin"])
async def get_admin_stats():
    """Get system statistics"""
    return {
        "app_name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "symbol": settings.SYMBOL,
        "current_time": datetime.utcnow(),
        "api_status": "operational"
    }


@app.get("/api/admin/cache-status", tags=["admin"])
async def get_cache_status():
    """Check cache status"""
    return {
        "cached_intervals": list(trading_engine.cache.keys()),
        "cache_size": len(trading_engine.cache),
        "expiry_seconds": trading_engine.cache_expiry
    }


# ==================== ERROR HANDLERS ====================

@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """Handle general exceptions"""
    return {
        "error": str(exc),
        "timestamp": datetime.utcnow()
    }


# ==================== DOCUMENTATION ====================

@app.get("/docs-html", response_class=HTMLResponse)
async def docs():
    """Interactive API documentation"""
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>ZAcademy AI - API Documentation</title>
        <meta charset="utf-8"/>
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <link href="https://fonts.googleapis.com/css?family=Roboto:300,400,700|Roboto+Mono:300,400,700" rel="stylesheet">
        <style>
            body {
                margin: 0;
                padding: 0;
                font-family: Roboto, sans-serif;
                background: #1e1e1e;
                color: #fff;
            }
            .header {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                padding: 40px;
                text-align: center;
            }
            .container {
                max-width: 1200px;
                margin: 0 auto;
                padding: 40px;
            }
            .section {
                background: #2d2d2d;
                padding: 20px;
                margin: 20px 0;
                border-radius: 8px;
                border-left: 4px solid #667eea;
            }
            h1, h2 { color: #667eea; }
            code {
                background: #1e1e1e;
                padding: 2px 6px;
                border-radius: 3px;
                font-family: 'Roboto Mono', monospace;
            }
            .endpoint {
                background: #1e1e1e;
                padding: 15px;
                margin: 10px 0;
                border-radius: 5px;
                border-left: 3px solid #764ba2;
            }
            .method {
                display: inline-block;
                padding: 5px 10px;
                border-radius: 3px;
                font-weight: bold;
                margin-right: 10px;
                font-family: 'Roboto Mono', monospace;
            }
            .get { background: #61affe; color: #fff; }
            .post { background: #49cc90; color: #fff; }
            .ws { background: #fca130; color: #fff; }
        </style>
    </head>
    <body>
        <div class="header">
            <h1>🤖 ZAcademy AI Trading Engine</h1>
            <p>Professional AI-powered trading signals for XAU/USD</p>
            <p>Version 1.0.0</p>
        </div>
        
        <div class="container">
            <div class="section">
                <h2>Authentication</h2>
                <div class="endpoint">
                    <span class="method post">POST</span>
                    <code>/api/auth/register</code>
                    <p>Register new user account</p>
                </div>
                <div class="endpoint">
                    <span class="method post">POST</span>
                    <code>/api/auth/login</code>
                    <p>Login user - returns JWT token</p>
                </div>
                <div class="endpoint">
                    <span class="method get">GET</span>
                    <code>/api/auth/me</code>
                    <p>Get current user information</p>
                </div>
            </div>
            
            <div class="section">
                <h2>Trading Signals</h2>
                <div class="endpoint">
                    <span class="method get">GET</span>
                    <code>/api/signals/analyze/scalp</code>
                    <p>Get M5 scalp analysis signal (FREE)</p>
                </div>
                <div class="endpoint">
                    <span class="method get">GET</span>
                    <code>/api/signals/analyze/swing</code>
                    <p>Get H4/H1 swing analysis signal (PRO)</p>
                </div>
                <div class="endpoint">
                    <span class="method get">GET</span>
                    <code>/api/signals/analyze/pro</code>
                    <p>Get combined PRO analysis (PRO)</p>
                </div>
                <div class="endpoint">
                    <span class="method get">GET</span>
                    <code>/api/signals/history</code>
                    <p>Get signal history</p>
                </div>
                <div class="endpoint">
                    <span class="method get">GET</span>
                    <code>/api/signals/stats</code>
                    <p>Get signal statistics</p>
                </div>
            </div>
            
            <div class="section">
                <h2>Market Data</h2>
                <div class="endpoint">
                    <span class="method get">GET</span>
                    <code>/api/market/price</code>
                    <p>Get current XAU/USD price</p>
                </div>
                <div class="endpoint">
                    <span class="method get">GET</span>
                    <code>/api/market/chart</code>
                    <p>Get chart data (OHLCV)</p>
                </div>
                <div class="endpoint">
                    <span class="method get">GET</span>
                    <code>/api/market/liquidity-zones</code>
                    <p>Get SMC liquidity zones</p>
                </div>
                <div class="endpoint">
                    <span class="method get">GET</span>
                    <code>/api/market/volume-anomalies</code>
                    <p>Get volume anomalies</p>
                </div>
                <div class="endpoint">
                    <span class="method get">GET</span>
                    <code>/api/market/technical-indicators</code>
                    <p>Get technical indicators</p>
                </div>
            </div>
            
            <div class="section">
                <h2>WebSocket Streaming</h2>
                <div class="endpoint">
                    <span class="method ws">WS</span>
                    <code>/ws/stream?token=YOUR_TOKEN</code>
                    <p>Real-time price streaming</p>
                </div>
                <div class="endpoint">
                    <span class="method ws">WS</span>
                    <code>/ws/signals?token=YOUR_TOKEN</code>
                    <p>Real-time signal streaming</p>
                </div>
            </div>
            
            <div class="section">
                <h2>API Documentation</h2>
                <p>For detailed API documentation, visit: <code>/docs</code></p>
            </div>
        </div>
    </body>
    </html>
    """


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.SERVER_HOST,
        port=settings.SERVER_PORT,
        reload=settings.DEBUG
    )
