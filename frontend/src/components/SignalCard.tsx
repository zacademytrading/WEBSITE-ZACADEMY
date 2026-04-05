/**
 * Signal Card Component
 * Menampilkan trading signal dengan animasi dan detail lengkap
 */

import React from "react";
import { SignalAnalysis } from "../types";
import { FiTrendingUp, FiTrendingDown, FiAlertCircle } from "react-icons/fi";
import { motion } from "framer-motion";

interface SignalCardProps {
  signal: SignalAnalysis | null;
  title: string;
  isLoading: boolean;
  onRefresh: () => void;
}

const getGradeColor = (grade: string): string => {
  switch (grade) {
    case "A+":
      return "from-green-500 to-emerald-500";
    case "A":
      return "from-green-400 to-green-600";
    case "B":
      return "from-yellow-400 to-yellow-600";
    case "C":
      return "from-red-400 to-red-600";
    default:
      return "from-gray-400 to-gray-600";
  }
};

const getDirectionColor = (direction: string): string => {
  if (direction === "BUY") return "bg-green-500/20 text-green-400 border-green-500";
  if (direction === "SELL") return "bg-red-500/20 text-red-400 border-red-500";
  return "bg-gray-500/20 text-gray-400 border-gray-500";
};

export const SignalCard: React.FC<SignalCardProps> = ({
  signal,
  title,
  isLoading,
  onRefresh,
}) => {
  if (isLoading) {
    return (
      <div className="bg-[#0f1419] border border-[#1e2329] rounded-lg p-6">
        <div className="animate-pulse space-y-4">
          <div className="h-8 bg-[#1e2329] rounded w-1/3" />
          <div className="space-y-3">
            <div className="h-4 bg-[#1e2329] rounded w-full" />
            <div className="h-4 bg-[#1e2329] rounded w-5/6" />
          </div>
        </div>
      </div>
    );
  }

  if (!signal) {
    return (
      <div className="bg-[#0f1419] border border-[#1e2329] rounded-lg p-6 flex items-center justify-center min-h-[300px]">
        <p className="text-gray-500">No signal data available</p>
      </div>
    );
  }

  const directionIcon =
    signal.direction === "BUY" ? (
      <FiTrendingUp className="text-green-500" size={24} />
    ) : signal.direction === "SELL" ? (
      <FiTrendingDown className="text-red-500" size={24} />
    ) : (
      <FiAlertCircle className="text-yellow-500" size={24} />
    );

  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3 }}
      className="bg-[#0f1419] border border-[#1e2329] rounded-lg p-6 hover:border-[#2a3139] transition-colors"
    >
      {/* Header */}
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center gap-3">
          {directionIcon}
          <div>
            <h3 className="text-lg font-semibold">{title}</h3>
            <p className="text-xs text-gray-500">{signal.timeframe}</p>
          </div>
        </div>
        <button
          onClick={onRefresh}
          className="px-3 py-1 bg-[#1e2329] hover:bg-[#2a3139] rounded-lg transition-colors text-sm"
        >
          Refresh
        </button>
      </div>

      {/* Main Direction Badge */}
      <div className="mb-6">
        <div
          className={`inline-flex items-center gap-2 px-4 py-2 rounded-lg border font-semibold ${getDirectionColor(
            signal.direction
          )}`}
        >
          {directectionIcon}
          {signal.direction}
        </div>
      </div>

      {/* Price Levels */}
      <div className="grid grid-cols-2 gap-4 mb-6">
        <div className="bg-[#1e2329] rounded-lg p-4">
          <p className="text-xs text-gray-500 mb-1">Entry Price</p>
          <p className="text-xl font-bold">${signal.price.toFixed(2)}</p>
        </div>
        <div className="bg-[#1e2329] rounded-lg p-4">
          <p className="text-xs text-gray-500 mb-1">Stop Loss</p>
          <p className="text-xl font-bold text-red-400">${signal.sl.toFixed(2)}</p>
        </div>
        <div className="bg-[#1e2329] rounded-lg p-4">
          <p className="text-xs text-gray-500 mb-1">Take Profit 1</p>
          <p className="text-xl font-bold text-green-400">${signal.tp1.toFixed(2)}</p>
        </div>
        <div className="bg-[#1e2329] rounded-lg p-4">
          <p className="text-xs text-gray-500 mb-1">Take Profit 2</p>
          <p className="text-xl font-bold text-green-400">${signal.tp2.toFixed(2)}</p>
        </div>
      </div>

      {/* Confidence Meter */}
      <div className="mb-6">
        <div className="flex items-center justify-between mb-2">
          <p className="text-sm font-semibold">Confidence</p>
          <p className="text-sm font-bold text-purple-400">{signal.confidence}%</p>
        </div>
        <div className="h-2 bg-[#1e2329] rounded-full overflow-hidden">
          <motion.div
            initial={{ width: 0 }}
            animate={{ width: `${signal.confidence}%` }}
            transition={{ duration: 0.5 }}
            className={`h-full bg-gradient-to-r ${getGradeColor(signal.grade)}`}
          />
        </div>
      </div>

      {/* Grade and RR */}
      <div className="grid grid-cols-2 gap-4 mb-6">
        <div className="bg-[#1e2329] rounded-lg p-4">
          <p className="text-xs text-gray-500 mb-1">Grade</p>
          <p className={`text-2xl font-bold bg-gradient-to-r ${getGradeColor(
            signal.grade
          )} bg-clip-text text-transparent`}>
            {signal.grade}
          </p>
        </div>
        <div className="bg-[#1e2329] rounded-lg p-4">
          <p className="text-xs text-gray-500 mb-1">Risk:Reward</p>
          <p className="text-2xl font-bold text-cyan-400">1:{signal.rr.toFixed(2)}</p>
        </div>
      </div>

      {/* Technical Data */}
      <div className="grid grid-cols-3 gap-3 mb-6">
        <div className="bg-[#1e2329] rounded p-3">
          <p className="text-xs text-gray-500">RSI</p>
          <p className="font-bold">{signal.rsi.toFixed(1)}</p>
        </div>
        <div className="bg-[#1e2329] rounded p-3">
          <p className="text-xs text-gray-500">ADX</p>
          <p className="font-bold">{signal.adx.toFixed(1)}</p>
        </div>
        <div className="bg-[#1e2329] rounded p-3">
          <p className="text-xs text-gray-500">ATR</p>
          <p className="font-bold">{signal.atr.toFixed(2)}</p>
        </div>
      </div>

      {/* Reasons */}
      <div>
        <p className="text-sm font-semibold mb-3">Entry Reasons:</p>
        <div className="space-y-2">
          {signal.reasons.map((reason, idx) => (
            <div
              key={idx}
              className="flex items-start gap-2 p-2 bg-[#1e2329] rounded text-sm"
            >
              <span className="text-green-500 font-bold">✓</span>
              <span className="text-gray-300">{reason}</span>
            </div>
          ))}
        </div>
      </div>

      {/* Strategy Badge */}
      <div className="mt-4 flex gap-2">
        <span className="inline-flex px-3 py-1 bg-purple-500/20 text-purple-300 text-xs rounded-full border border-purple-500/50">
          {signal.strategy}
        </span>
        <span className="inline-flex px-3 py-1 bg-pink-500/20 text-pink-300 text-xs rounded-full border border-pink-500/50">
          {signal.market_bias}
        </span>
      </div>
    </motion.div>
  );
};
