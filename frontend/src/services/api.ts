/**
 * API Service - Komunikasi dengan Backend
 */

import axios, { AxiosInstance, AxiosError } from "axios";

const API_BASE_URL = process.env.REACT_APP_API_URL || "http://localhost:8000/api";

class APIClient {
  private client: AxiosInstance;
  private token: string | null = null;

  constructor() {
    this.client = axios.create({
      baseURL: API_BASE_URL,
      headers: {
        "Content-Type": "application/json",
      },
    });

    // Load token from localStorage
    this.token = localStorage.getItem("access_token");
    this.updateAuthHeader();
  }

  private updateAuthHeader() {
    if (this.token) {
      this.client.defaults.params = {
        token: this.token,
        ...this.client.defaults.params,
      };
    }
  }

  public setToken(token: string) {
    this.token = token;
    localStorage.setItem("access_token", token);
    this.updateAuthHeader();
  }

  public clearToken() {
    this.token = null;
    localStorage.removeItem("access_token");
    delete this.client.defaults.params.token;
  }

  // ==================== AUTH ====================

  async register(
    email: string,
    username: string,
    password: string,
    fullName?: string
  ) {
    return this.client.post("/auth/register", {
      email,
      username,
      password,
      full_name: fullName,
    });
  }

  async login(email: string, password: string) {
    const response = await this.client.post("/auth/login", { email, password });
    if (response.data.access_token) {
      this.setToken(response.data.access_token);
    }
    return response.data;
  }

  async getMe() {
    return this.client.get("/auth/me");
  }

  // ==================== SIGNALS ====================

  async getScalpSignal() {
    return this.client.get("/signals/analyze/scalp");
  }

  async getSwingSignal() {
    return this.client.get("/signals/analyze/swing");
  }

  async getProAnalysis() {
    return this.client.get("/signals/analyze/pro");
  }

  async getSignalHistory(limit = 50, skip = 0) {
    return this.client.get("/signals/history", {
      params: { limit, skip },
    });
  }

  async getSignalStats(days = 30) {
    return this.client.get("/signals/stats", {
      params: { days },
    });
  }

  // ==================== MARKET DATA ====================

  async getCurrentPrice() {
    return this.client.get("/market/price");
  }

  async getChartData(timeframe: string) {
    return this.client.get("/market/chart", {
      params: { timeframe },
    });
  }

  async getLiquidityZones(timeframe: string, lookback: number) {
    return this.client.get("/market/liquidity-zones", {
      params: { timeframe, lookback },
    });
  }

  async getVolumeAnomalies(timeframe: string, lookback: number) {
    return this.client.get("/market/volume-anomalies", {
      params: { timeframe, lookback },
    });
  }

  async getTechnicalIndicators(timeframe: string) {
    return this.client.get("/market/technical-indicators", {
      params: { timeframe },
    });
  }

  // ==================== WEBSOCKET ====================

  connectPriceStream(
    onMessage: (data: any) => void,
    onError?: (error: Event) => void
  ) {
    const protocol = window.location.protocol === "https:" ? "wss:" : "ws:";
    const wsURL = `${protocol}//${window.location.hostname}:${process.env.REACT_APP_WS_PORT || "8000"}/ws/stream?token=${this.token}`;

    const ws = new WebSocket(wsURL);

    ws.onopen = () => {
      console.log("✓ Connected to price stream");
    };

    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        onMessage(data);
      } catch (e) {
        console.error("WebSocket parse error:", e);
      }
    };

    ws.onerror = (error) => {
      console.error("WebSocket error:", error);
      if (onError) onError(error);
    };

    return ws;
  }

  connectSignalStream(
    onMessage: (data: any) => void,
    onError?: (error: Event) => void
  ) {
    const protocol = window.location.protocol === "https:" ? "wss:" : "ws:";
    const wsURL = `${protocol}//${window.location.hostname}:${process.env.REACT_APP_WS_PORT || "8000"}/ws/signals?token=${this.token}`;

    const ws = new WebSocket(wsURL);

    ws.onopen = () => {
      console.log("✓ Connected to signal stream");
    };

    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        onMessage(data);
      } catch (e) {
        console.error("WebSocket parse error:", e);
      }
    };

    ws.onerror = (error) => {
      console.error("WebSocket error:", error);
      if (onError) onError(error);
    };

    return ws;
  }
}

export const apiClient = new APIClient();
export default APIClient;
