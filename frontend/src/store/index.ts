/**
 * Zustand Store - Global State Management
 */

import { create } from "zustand";
import { User, Signal, SignalAnalysis, ProAnalysis } from "../types";
import { apiClient } from "../services/api";

// ==================== AUTH STORE ====================

interface AuthStore {
  user: User | null;
  token: string | null;
  isLoading: boolean;
  error: string | null;

  // Actions
  login: (email: string, password: string) => Promise<void>;
  register: (
    email: string,
    username: string,
    password: string,
    fullName?: string
  ) => Promise<void>;
  logout: () => void;
  fetchMe: () => Promise<void>;
}

export const useAuthStore = create<AuthStore>((set) => ({
  user: null,
  token: localStorage.getItem("access_token"),
  isLoading: false,
  error: null,

  login: async (email: string, password: string) => {
    set({ isLoading: true, error: null });
    try {
      const data = await apiClient.login(email, password);
      set({
        token: data.access_token,
        isLoading: false,
      });
      // Fetch user data
      const meResponse = await apiClient.getMe();
      set({ user: meResponse.data });
    } catch (error: any) {
      set({
        error: error.response?.data?.detail || "Login failed",
        isLoading: false,
      });
      throw error;
    }
  },

  register: async (
    email: string,
    username: string,
    password: string,
    fullName?: string
  ) => {
    set({ isLoading: true, error: null });
    try {
      await apiClient.register(email, username, password, fullName);
      set({ isLoading: false });
    } catch (error: any) {
      set({
        error: error.response?.data?.detail || "Registration failed",
        isLoading: false,
      });
      throw error;
    }
  },

  logout: () => {
    apiClient.clearToken();
    set({ user: null, token: null });
  },

  fetchMe: async () => {
    try {
      const response = await apiClient.getMe();
      set({ user: response.data });
    } catch (error) {
      console.error("Failed to fetch user:", error);
    }
  },
}));

// ==================== SIGNAL STORE ====================

interface SignalStore {
  currentScalpSignal: SignalAnalysis | null;
  currentSwingSignal: SignalAnalysis | null;
  currentProAnalysis: ProAnalysis | null;
  signals: Signal[];
  isLoading: boolean;
  error: string | null;

  // Actions
  fetchScalpSignal: () => Promise<void>;
  fetchSwingSignal: () => Promise<void>;
  fetchProAnalysis: () => Promise<void>;
  fetchSignalHistory: (limit?: number) => Promise<void>;
  setCurrentSignal: (signal: SignalAnalysis | null) => void;
}

export const useSignalStore = create<SignalStore>((set) => ({
  currentScalpSignal: null,
  currentSwingSignal: null,
  currentProAnalysis: null,
  signals: [],
  isLoading: false,
  error: null,

  fetchScalpSignal: async () => {
    set({ isLoading: true, error: null });
    try {
      const response = await apiClient.getScalpSignal();
      set({
        currentScalpSignal: response.data,
        isLoading: false,
      });
    } catch (error: any) {
      set({
        error: error.response?.data?.detail || "Failed to fetch scalp signal",
        isLoading: false,
      });
    }
  },

  fetchSwingSignal: async () => {
    set({ isLoading: true, error: null });
    try {
      const response = await apiClient.getSwingSignal();
      set({
        currentSwingSignal: response.data,
        isLoading: false,
      });
    } catch (error: any) {
      set({
        error: error.response?.data?.detail || "Failed to fetch swing signal",
        isLoading: false,
      });
    }
  },

  fetchProAnalysis: async () => {
    set({ isLoading: true, error: null });
    try {
      const response = await apiClient.getProAnalysis();
      set({
        currentProAnalysis: response.data,
        currentSwingSignal: response.data.swing,
        currentScalpSignal: response.data.scalp,
        isLoading: false,
      });
    } catch (error: any) {
      set({
        error: error.response?.data?.detail || "Failed to fetch PRO analysis",
        isLoading: false,
      });
    }
  },

  fetchSignalHistory: async (limit = 50) => {
    try {
      const response = await apiClient.getSignalHistory(limit);
      set({ signals: response.data });
    } catch (error) {
      console.error("Failed to fetch signal history:", error);
    }
  },

  setCurrentSignal: (signal: SignalAnalysis | null) => {
    set({ currentScalpSignal: signal });
  },
}));

// ==================== MARKET STORE ====================

interface MarketStore {
  currentPrice: number | null;
  isLoading: boolean;
  error: string | null;
  priceHistory: number[];

  // Actions
  fetchPrice: () => Promise<void>;
  addPricePoint: (price: number) => void;
}

export const useMarketStore = create<MarketStore>((set) => ({
  currentPrice: null,
  isLoading: false,
  error: null,
  priceHistory: [],

  fetchPrice: async () => {
    try {
      const response = await apiClient.getCurrentPrice();
      set({
        currentPrice: response.data.current_price,
        error: null,
      });
    } catch (error: any) {
      set({
        error: error.response?.data?.detail || "Failed to fetch price",
      });
    }
  },

  addPricePoint: (price: number) => {
    set((state) => ({
      priceHistory: [...state.priceHistory.slice(-59), price],
      currentPrice: price,
    }));
  },
}));

// ==================== UI STORE ====================

interface UIStore {
  sidebarOpen: boolean;
  currentTab: string;
  notifications: Array<{
    id: string;
    type: "success" | "error" | "info" | "warning";
    message: string;
  }>;

  // Actions
  toggleSidebar: () => void;
  setCurrentTab: (tab: string) => void;
  addNotification: (
    message: string,
    type?: "success" | "error" | "info" | "warning"
  ) => void;
  removeNotification: (id: string) => void;
}

export const useUIStore = create<UIStore>((set) => ({
  sidebarOpen: true,
  currentTab: "dashboard",
  notifications: [],

  toggleSidebar: () => {
    set((state) => ({
      sidebarOpen: !state.sidebarOpen,
    }));
  },

  setCurrentTab: (tab: string) => {
    set({ currentTab: tab });
  },

  addNotification: (message: string, type = "info") => {
    const id = Date.now().toString();
    set((state) => ({
      notifications: [
        ...state.notifications,
        { id, type, message },
      ],
    }));

    // Auto remove after 5 seconds
    setTimeout(() => {
      set((state) => ({
        notifications: state.notifications.filter((n) => n.id !== id),
      }));
    }, 5000);
  },

  removeNotification: (id: string) => {
    set((state) => ({
      notifications: state.notifications.filter((n) => n.id !== id),
    }));
  },
}));
