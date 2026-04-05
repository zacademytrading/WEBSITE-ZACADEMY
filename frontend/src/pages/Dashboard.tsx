/**
 * Dashboard Page
 * Halaman utama dengan real-time signals dan market data
 */

import React, { useEffect, useState } from "react";
import { useAuthStore, useSignalStore, useMarketStore, useUIStore } from "../store";
import { apiClient } from "../services/api";
import { SignalCard } from "./SignalCard";
import { TradingChart } from "./TradingChart";
import { motion } from "framer-motion";
import { FiRefreshCw, FiClock } from "react-icons/fi";

export const Dashboard: React.FC = () => {
  const { user } = useAuthStore();
  const {
    currentScalpSignal,
    currentProAnalysis,
    isLoading: signalLoading,
    fetchScalpSignal,
    fetchProAnalysis,
  } = useSignalStore();
  const { currentPrice, fetchPrice } = useMarketStore();
  const [chartData, setChartData] = useState(null);
  const [timeframe, setTimeframe] = useState("1h");
  const [lastUpdate, setLastUpdate] = useState(new Date());

  // Fetch initial data
  useEffect(() => {
    const loadData = async () => {
      await fetchPrice();
      if (user?.plan === "PRO") {
        await fetchProAnalysis();
      } else {
        await fetchScalpSignal();
      }
      // Load chart data
      try {
        const response = await apiClient.getChartData(timeframe);
        setChartData(response.data.candles);
      } catch (error) {
        console.error("Failed to fetch chart:", error);
      }
    };

    loadData();

    // Set up auto-refresh every 30 seconds
    const interval = setInterval(() => {
      loadData();
      setLastUpdate(new Date());
    }, 30000);

    return () => clearInterval(interval);
  }, [user?.plan, fetchPrice, fetchScalpSignal, fetchProAnalysis, timeframe]);

  const handleRefreshSignal = async () => {
    if (user?.plan === "PRO") {
      await fetchProAnalysis();
    } else {
      await fetchScalpSignal();
    }
    setLastUpdate(new Date());
  };

  const handleTimeframeChange = async (tf: string) => {
    setTimeframe(tf);
    try {
      const response = await apiClient.getChartData(tf);
      setChartData(response.data.candles);
    } catch (error) {
      console.error("Failed to fetch chart:", error);
    }
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <motion.div
        initial={{ opacity: 0, y: -20 }}
        animate={{ opacity: 1, y: 0 }}
        className="flex items-center justify-between"
      >
        <div>
          <h1 className="text-4xl font-bold">Dashboard</h1>
          <p className="text-gray-500">Welcome back, {user?.username}</p>
        </div>
        <div className="flex items-center gap-2 text-gray-500 text-sm">
          <FiClock size={16} />
          <span>Last update: {lastUpdate.toLocaleTimeString()}</span>
        </div>
      </motion.div>

      {/* Price Display */}
      <motion.div
        initial={{ opacity: 0, scale: 0.95 }}
        animate={{ opacity: 1, scale: 1 }}
        transition={{ delay: 0.1 }}
        className="bg-gradient-to-r from-purple-600 to-pink-600 rounded-lg p-6"
      >
        <p className="text-sm opacity-90">XAU/USD Current Price</p>
        <div className="flex items-end justify-between">
          <h2 className="text-5xl font-bold">
            ${currentPrice?.toFixed(2) || "Loading..."}
          </h2>
          <button
            onClick={handleRefreshSignal}
            className="p-2 hover:bg-white/20 rounded-lg transition-colors"
            disabled={signalLoading}
          >
            <FiRefreshCw
              size={20}
              className={signalLoading ? "animate-spin" : ""}
            />
          </button>
        </div>
      </motion.div>

      {/* Signals Grid */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.2 }}
        className="grid grid-cols-1 lg:grid-cols-2 gap-6"
      >
        {/* Scalp Signal */}
        <SignalCard
          signal={
            user?.plan === "PRO"
              ? currentProAnalysis?.scalp || null
              : currentScalpSignal
          }
          title={user?.plan === "PRO" ? "Scalp Analysis (M5)" : "Analysis"}
          isLoading={signalLoading}
          onRefresh={handleRefreshSignal}
        />

        {/* Swing Signal (PRO only) */}
        {user?.plan === "PRO" && (
          <SignalCard
            signal={currentProAnalysis?.swing || null}
            title="Swing Analysis (H4/H1)"
            isLoading={signalLoading}
            onRefresh={handleRefreshSignal}
          />
        )}
      </motion.div>

      {/* Chart */}
      {chartData && (
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.3 }}
        >
          <TradingChart
            candles={chartData}
            timeframe={timeframe}
            onTimeframeChange={handleTimeframeChange}
          />
        </motion.div>
      )}

      {/* PRO Recommendation */}
      {user?.plan === "PRO" && currentProAnalysis?.recommendation && (
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.4 }}
          className="bg-[#0f1419] border-2 border-purple-500/50 rounded-lg p-6"
        >
          <p className="text-sm text-purple-300 font-semibold mb-2">
            PRO Recommendation
          </p>
          <p className="text-lg font-semibold">
            {currentProAnalysis.recommendation}
          </p>
        </motion.div>
      )}
    </div>
  );
};
