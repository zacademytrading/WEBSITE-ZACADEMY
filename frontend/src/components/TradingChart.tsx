/**
 * Trading Chart Component
 * Candlestick chart dengan lightweight-charts
 */

import React, { useEffect, useRef, useState } from "react";
import {
  createChart,
  IChartApi,
  ISeriesApi,
  Time,
  ChartOptions,
} from "lightweight-charts";
import { CandleData } from "../types";

interface TradingChartProps {
  candles: CandleData[];
  timeframe: string;
  onTimeframeChange: (timeframe: string) => void;
}

const timeframes = ["5min", "15min", "1h", "4h", "1day", "1week"];

export const TradingChart: React.FC<TradingChartProps> = ({
  candles,
  timeframe,
  onTimeframeChange,
}) => {
  const container = useRef<HTMLDivElement>(null);
  const chart = useRef<IChartApi | null>(null);
  const series = useRef<ISeriesApi<"Candlestick"> | null>(null);
  const [isLoading, setIsLoading] = useState(false);

  const chartOptions: ChartOptions = {
    layout: {
      textColor: "#9ca3af",
      background: { color: "#0f1419" },
    },
    timeScale: {
      timeVisible: true,
      secondsVisible: false,
    },
    grid: {
      horzLines: {
        color: "#1e2329",
      },
      vertLines: {
        color: "#1e2329",
      },
    },
  };

  useEffect(() => {
    if (!container.current) return;

    // Create chart
    chart.current = createChart(container.current, {
      ...chartOptions,
      width: container.current.clientWidth,
      height: 400,
    });

    // Create candlestick series
    series.current = chart.current.addCandlestickSeries({
      upColor: "#26a69a",
      downColor: "#ef5350",
      borderUpColor: "#26a69a",
      borderDownColor: "#ef5350",
      wickUpColor: "#26a69a",
      wickDownColor: "#ef5350",
    });

    // Add data
    const chartData = candles.map((candle) => ({
      time: Math.floor(new Date(candle.time).getTime() / 1000) as Time,
      open: candle.open,
      high: candle.high,
      low: candle.low,
      close: candle.close,
    }));

    series.current.setData(chartData);

    // Fit content
    chart.current.timeScale().fitContent();

    // Handle resize
    const handleResize = () => {
      if (container.current && chart.current) {
        const width = container.current.clientWidth;
        const height = container.current.clientHeight;
        chart.current.applyOptions({ width, height });
      }
    };

    window.addEventListener("resize", handleResize);

    return () => {
      window.removeEventListener("resize", handleResize);
      if (chart.current) {
        chart.current.remove();
      }
    };
  }, []);

  useEffect(() => {
    if (!series.current || candles.length === 0) return;

    const chartData = candles.map((candle) => ({
      time: Math.floor(new Date(candle.time).getTime() / 1000) as Time,
      open: candle.open,
      high: candle.high,
      low: candle.low,
      close: candle.close,
    }));

    series.current.setData(chartData);
    if (chart.current) {
      chart.current.timeScale().fitContent();
    }
  }, [candles]);

  return (
    <div className="bg-[#0f1419] border border-[#1e2329] rounded-lg overflow-hidden">
      {/* Timeframe Selector */}
      <div className="flex gap-2 p-4 border-b border-[#1e2329] overflow-x-auto">
        {timeframes.map((tf) => (
          <button
            key={tf}
            onClick={() => onTimeframeChange(tf)}
            className={`px-3 py-1 rounded text-sm font-medium transition-colors whitespace-nowrap ${
              timeframe === tf
                ? "bg-gradient-to-r from-purple-500 to-pink-500 text-white"
                : "bg-[#1e2329] text-gray-400 hover:text-white"
            }`}
          >
            {tf}
          </button>
        ))}
      </div>

      {/* Chart */}
      <div ref={container} className="w-full h-[400px]" />

      {/* Loading Indicator */}
      {isLoading && (
        <div className="absolute inset-0 bg-black/40 flex items-center justify-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-purple-500" />
        </div>
      )}
    </div>
  );
};
