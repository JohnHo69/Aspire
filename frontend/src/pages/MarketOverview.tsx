import React from 'react';

export const MarketOverview: React.FC<{ onAssetSelect: (symbol: string) => void }> = ({ onAssetSelect }) => {
  return (
    <div>
      <h1 className="text-3xl font-bold text-white mb-6">Market Overview</h1>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4 mb-6">
        {/* Crypto Overview - LIVE */}
        <div className="bg-slate-800 p-6 rounded border border-slate-700">
          <div className="flex justify-between items-center mb-4">
            <h2 className="text-lg font-semibold text-white">Top Crypto Assets</h2>
            <span className="px-2 py-1 bg-green-900 text-green-200 text-xs rounded font-mono">LIVE</span>
          </div>
          <div className="space-y-2 text-slate-300 text-sm">
            <div className="flex justify-between cursor-pointer hover:text-white" onClick={() => onAssetSelect('BTC')}>
              <span>Bitcoin (BTC)</span>
              <span className="text-green-400">? +2.5%</span>
            </div>
            <div className="flex justify-between cursor-pointer hover:text-white" onClick={() => onAssetSelect('ETH')}>
              <span>Ethereum (ETH)</span>
              <span className="text-green-400">? +1.2%</span>
            </div>
            <div className="flex justify-between cursor-pointer hover:text-white" onClick={() => onAssetSelect('SOL')}>
              <span>Solana (SOL)</span>
              <span className="text-red-400">? -0.8%</span>
            </div>
          </div>
        </div>

        {/* Equities Overview */}
        <div className="bg-slate-800 p-6 rounded border border-slate-700">
          <h2 className="text-lg font-semibold text-white mb-4">Top Equities</h2>
          <div className="space-y-2 text-slate-300 text-sm">
            <div className="flex justify-between cursor-pointer hover:text-white" onClick={() => onAssetSelect('AAPL')}>
              <span>Apple (AAPL)</span>
              <span className="text-green-400">? +1.8%</span>
            </div>
            <div className="flex justify-between cursor-pointer hover:text-white" onClick={() => onAssetSelect('MSFT')}>
              <span>Microsoft (MSFT)</span>
              <span className="text-green-400">? +0.9%</span>
            </div>
            <div className="flex justify-between cursor-pointer hover:text-white" onClick={() => onAssetSelect('TSLA')}>
              <span>Tesla (TSLA)</span>
              <span className="text-red-400">? -1.2%</span>
            </div>
          </div>
        </div>

        {/* Market Status */}
        <div className="bg-slate-800 p-6 rounded border border-slate-700">
          <h2 className="text-lg font-semibold text-white mb-4">Market Status</h2>
          <div className="space-y-2 text-slate-300 text-sm">
            <div className="flex justify-between">
              <span>Live Data</span>
              <span className="text-green-400">? Connected</span>
            </div>
            <div className="flex justify-between">
              <span>Database</span>
              <span className="text-green-400">? Healthy</span>
            </div>
            <div className="flex justify-between">
              <span>AI Service</span>
              <span className="text-yellow-400">? Loading</span>
            </div>
          </div>
        </div>
      </div>

      {/* Placeholder for Charts */}
      <div className="bg-slate-800 p-6 rounded border border-slate-700">
        <h2 className="text-lg font-semibold text-white mb-4">24h Performance</h2>
        <div className="h-64 flex items-center justify-center bg-slate-700 rounded">
          <p className="text-slate-400">Chart component (TradingView Lightweight Charts)</p>
        </div>
      </div>
    </div>
  );
};
