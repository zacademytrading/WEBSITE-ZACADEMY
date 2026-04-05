/**
 * TypeScript Type Definitions
 */

// ==================== AUTH ====================

export interface User {
  id: string;
  email: string;
  username: string;
  full_name?: string;
  plan: "FREE" | "PRO" | "ENTERPRISE";
  expiry_date?: string;
  created_at: string;
  avatar_url?: string;
}

export interface AuthResponse {
  access_token: string;
  token_type: string;
  user_id: string;
}

// ==================== SIGNALS ====================

export interface Signal {
  id: string;
  user_id: string;
  symbol: string;
  direction: "BUY" | "SELL" | "WAIT";
  strategy: string;
  timeframe: string;
  entry_price: number;
  stop_loss: number;
  take_profit_1: number;
  take_profit_2: number;
  confidence: number;
  grade: "A+" | "A" | "B" | "C";
  risk_reward: number;
  reasons: string[];
  status: string;
  created_at: string;
}

export interface SignalAnalysis {
  price: number;
  direction: "BUY" | "SELL" | "WAIT";
  sl: number;
  tp1: number;
  tp2: number;
  confidence: number;
  reasons: string[];
  grade: "A+" | "A" | "B" | "C";
  timeframe: string;
  rr: number;
  strategy: string;
  market_bias: string;
  atr: number;
  rsi: number;
  adx: number;
}

export interface ProAnalysis {
  swing: SignalAnalysis & {
    limit_zone?: string;
    daily_pivots?: Record<string, number>;
  };
  scalp: SignalAnalysis;
  recommendation: string;
  current_price?: number;
  timestamp: string;
}

// ==================== MARKET DATA ====================

export interface CandleData {
  time: string;
  open: number;
  high: number;
  low: number;
  close: number;
  volume: number;
}

export interface ChartData {
  symbol: string;
  timeframe: string;
  candles: CandleData[];
  last_update: string;
}

export interface TechnicalIndicators {
  symbol: string;
  timeframe: string;
  price: number;
  ema: {
    ema9: number;
    ema21: number;
    ema50: number;
    ema200: number;
  };
  rsi: {
    value: number;
    level: string;
  };
  macd: {
    value: number;
    signal: number;
    histogram: number;
  };
  atr: number;
  adx: number;
  bollinger_bands: {
    high: number;
    mid: number;
    low: number;
  };
  timestamp: string;
}

export interface LiquidityZone {
  level: number;
  volume_ratio: number;
  strength: "STRONG" | "MODERATE";
}

export interface LiquidityZones {
  symbol: string;
  timeframe: string;
  current_price: number;
  support_zones: LiquidityZone[];
  resistance_zones: LiquidityZone[];
  timestamp: string;
}

export interface VolumeAnomaly {
  candle_index: number;
  volume_ratio: number;
  direction: "UP" | "DOWN";
  strength: "EXTREME" | "STRONG";
  price: number;
  body_size: number;
}

export interface VolumeAnomalies {
  symbol: string;
  timeframe: string;
  anomalies: VolumeAnomaly[];
  average_volume: number;
  timestamp: string;
}

// ==================== TRADES ====================

export interface Trade {
  id: string;
  user_id: string;
  symbol: string;
  direction: "BUY" | "SELL";
  entry_price: number;
  exit_price?: number;
  stop_loss: number;
  take_profit_1: number;
  take_profit_2: number;
  quantity: number;
  risk_amount: number;
  profit_amount?: number;
  status: "OPEN" | "CLOSED" | "CANCELLED";
  opened_at: string;
  closed_at?: string;
}

// ==================== UI STATE ====================

export interface UIState {
  isLoading: boolean;
  error: string | null;
  notification: {
    type: "success" | "error" | "info" | "warning";
    message: string;
  } | null;
}

export interface ChartState {
  timeframe: "5min" | "15min" | "1h" | "4h" | "1day" | "1week";
  theme: "light" | "dark";
}
