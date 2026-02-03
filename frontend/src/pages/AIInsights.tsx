import React from 'react';

export const AIInsights: React.FC = () => {
  return (
    <div>
      <h1 className="text-3xl font-bold text-white mb-6">AI Insights</h1>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Pattern Detection */}
        <div className="bg-slate-800 p-6 rounded border border-slate-700">
          <div className="flex justify-between items-start mb-4">
            <h2 className="text-lg font-semibold text-white">Pattern Detection</h2>
            <span className="text-xs bg-blue-900 text-blue-200 px-2 py-1 rounded">Model: aspire-v1</span>
          </div>
          <div className="space-y-3 text-slate-300 text-sm">
            <div>
              <p className="font-mono text-xs text-slate-500">Bitcoin (BTC)</p>
              <p className="text-white mt-1">Double top formation detected at $45,000 level</p>
              <div className="flex justify-between mt-2 text-xs">
                <span>Confidence: 78%</span>
                <span className="text-yellow-400">? Medium</span>
              </div>
            </div>
          </div>
        </div>

        {/* Price Forecasting */}
        <div className="bg-slate-800 p-6 rounded border border-slate-700">
          <div className="flex justify-between items-start mb-4">
            <h2 className="text-lg font-semibold text-white">Price Forecasting</h2>
            <span className="text-xs bg-blue-900 text-blue-200 px-2 py-1 rounded">Model: aspire-v1</span>
          </div>
          <div className="space-y-3 text-slate-300 text-sm">
            <div>
              <p className="font-mono text-xs text-slate-500">Ethereum (ETH)</p>
              <p className="text-white mt-1">Predicted range: $2,400 - $2,550 over next 30 days</p>
              <div className="flex justify-between mt-2 text-xs">
                <span>Confidence: 62%</span>
                <span className="text-yellow-400">? Medium</span>
              </div>
            </div>
          </div>
        </div>

        {/* Regime Classification */}
        <div className="bg-slate-800 p-6 rounded border border-slate-700">
          <div className="flex justify-between items-start mb-4">
            <h2 className="text-lg font-semibold text-white">Market Regime</h2>
            <span className="text-xs bg-blue-900 text-blue-200 px-2 py-1 rounded">Model: aspire-v1</span>
          </div>
          <div className="space-y-3 text-slate-300 text-sm">
            <div>
              <p className="font-mono text-xs text-slate-500">S&P 500 (SPY)</p>
              <p className="text-white mt-1">Current regime: Ranging (consolidation phase)</p>
              <div className="flex justify-between mt-2 text-xs">
                <span>Confidence: 85%</span>
                <span className="text-green-400">? High</span>
              </div>
            </div>
          </div>
        </div>

        {/* Model Comparison */}
        <div className="bg-slate-800 p-6 rounded border border-slate-700">
          <h2 className="text-lg font-semibold text-white mb-4">Model Disagreement</h2>
          <div className="text-slate-400 text-sm">
            <p className="mb-3">When models disagree, uncertainty is higher.</p>
            <div className="bg-slate-700 p-3 rounded text-xs font-mono">
              <p>Bitcoin (BTC):</p>
              <p className="text-green-400">Model A: Bullish (72%)</p>
              <p className="text-yellow-400">Model B: Neutral (58%)</p>
              <p className="text-red-400">Model C: Bearish (51%)</p>
              <p className="text-orange-400 mt-2">? Recommendation: Use with caution</p>
            </div>
          </div>
        </div>
      </div>

      {/* Safety Notice */}
      <div className="mt-6 bg-green-900 border border-green-700 p-4 rounded">
        <p className="text-green-200 text-sm">
          ? All AI outputs are for analysis only. Confidence scores must exceed 70% for high-confidence recommendations.
          Models disagree is shown explicitly. No execution recommendations provided.
        </p>
      </div>
    </div>
  );
};
