import React from 'react';

interface AssetDetailProps {
  symbol: string;
}

export const AssetDetail: React.FC<AssetDetailProps> = ({ symbol }) => {
  return (
    <div>
      <h1 className="text-3xl font-bold text-white mb-6">{symbol} - Asset Detail</h1>

      <div className="grid grid-cols-1 lg:grid-cols-4 gap-4 mb-6">
        <div className="bg-slate-800 p-4 rounded border border-slate-700">
          <p className="text-slate-400 text-sm">Current Price</p>
          <p className="text-2xl font-bold text-white mt-2">$45,234.50</p>
          <p className="text-green-400 text-sm mt-1">? +2.5% (24h)</p>
        </div>
        <div className="bg-slate-800 p-4 rounded border border-slate-700">
          <p className="text-slate-400 text-sm">24h Volume</p>
          <p className="text-2xl font-bold text-white mt-2">$28.5B</p>
        </div>
        <div className="bg-slate-800 p-4 rounded border border-slate-700">
          <p className="text-slate-400 text-sm">Market Cap</p>
          <p className="text-2xl font-bold text-white mt-2">$890B</p>
        </div>
        <div className="bg-slate-800 p-4 rounded border border-slate-700">
          <p className="text-slate-400 text-sm">Sentiment</p>
          <p className="text-2xl font-bold text-green-400 mt-2">+0.62</p>
          <p className="text-green-400 text-sm mt-1">Bullish</p>
        </div>
      </div>

      {/* Chart Placeholder */}
      <div className="bg-slate-800 p-6 rounded border border-slate-700 mb-6">
        <h2 className="text-lg font-semibold text-white mb-4">Price Chart (7 Days)</h2>
        <div className="h-80 flex items-center justify-center bg-slate-700 rounded">
          <p className="text-slate-400">Chart component (TradingView Lightweight Charts)</p>
        </div>
      </div>

      {/* AI Insights for this Asset */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-slate-800 p-6 rounded border border-slate-700">
          <h2 className="text-lg font-semibold text-white mb-4">AI Analysis</h2>
          <div className="space-y-3 text-slate-300 text-sm">
            <div>
              <p className="text-white font-mono text-xs mb-1">Pattern Detection</p>
              <p>Strong support at $44,000 level. Watch for breakout above $46,000.</p>
              <p className="text-xs text-slate-500 mt-1">Confidence: 75%</p>
            </div>
            <div className="border-t border-slate-600 pt-3">
              <p className="text-white font-mono text-xs mb-1">Forecast (30d)</p>
              <p>Range: $43,000 - $48,000. Moderate upside bias.</p>
              <p className="text-xs text-slate-500 mt-1">Confidence: 68%</p>
            </div>
          </div>
        </div>

        <div className="bg-slate-800 p-6 rounded border border-slate-700">
          <h2 className="text-lg font-semibold text-white mb-4">Recent Sentiment</h2>
          <div className="space-y-2 text-slate-300 text-sm">
            <div className="flex justify-between">
              <span>Twitter/X</span>
              <span className="text-green-400">? 450 mentions</span>
            </div>
            <div className="flex justify-between">
              <span>Reddit</span>
              <span className="text-green-400">? 120 mentions</span>
            </div>
            <div className="flex justify-between">
              <span>News</span>
              <span className="text-green-400">? 80 articles</span>
            </div>
            <p className="text-xs text-slate-400 mt-3">Data from last 24 hours</p>
          </div>
        </div>
      </div>
    </div>
  );
};
