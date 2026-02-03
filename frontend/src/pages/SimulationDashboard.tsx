import React, { useState } from 'react';

export const SimulationDashboard: React.FC = () => {
  const [portfolioValue, setPortfolioValue] = useState(105000);
  const [initialCapital] = useState(100000);
  const [cash, setCash] = useState(25000);

  const portfolioReturn = portfolioValue - initialCapital;
  const returnPct = (portfolioReturn / initialCapital) * 100;

  return (
    <div>
      <h1 className="text-3xl font-bold text-white mb-6">Simulation Dashboard</h1>

      {/* Safety Warning */}
      <div className="mb-6 bg-green-900 border border-green-700 p-4 rounded">
        <p className="text-green-200 text-sm font-semibold">
          ? SIMULATION MODE - All trades are simulated. NO REAL MONEY AT RISK.
        </p>
      </div>

      {/* Portfolio Overview */}
      <div className="grid grid-cols-1 lg:grid-cols-4 gap-4 mb-6">
        <div className="bg-slate-800 p-4 rounded border border-slate-700">
          <p className="text-slate-400 text-sm">Portfolio Value</p>
          <p className="text-2xl font-bold text-white mt-2">${portfolioValue.toLocaleString()}</p>
        </div>
        <div className="bg-slate-800 p-4 rounded border border-slate-700">
          <p className="text-slate-400 text-sm">Total Return</p>
          <p className={`text-2xl font-bold mt-2 ${returnPct >= 0 ? 'text-green-400' : 'text-red-400'}`}>
            ${portfolioReturn.toLocaleString()}
          </p>
          <p className={`text-sm mt-1 ${returnPct >= 0 ? 'text-green-400' : 'text-red-400'}`}>
            {returnPct >= 0 ? '?' : '?'} {Math.abs(returnPct).toFixed(2)}%
          </p>
        </div>
        <div className="bg-slate-800 p-4 rounded border border-slate-700">
          <p className="text-slate-400 text-sm">Cash Available</p>
          <p className="text-2xl font-bold text-white mt-2">${cash.toLocaleString()}</p>
        </div>
        <div className="bg-slate-800 p-4 rounded border border-slate-700">
          <p className="text-slate-400 text-sm">Initial Capital</p>
          <p className="text-2xl font-bold text-white mt-2">${initialCapital.toLocaleString()}</p>
        </div>
      </div>

      {/* Positions */}
      <div className="bg-slate-800 p-6 rounded border border-slate-700 mb-6">
        <h2 className="text-lg font-semibold text-white mb-4">Current Positions</h2>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead className="border-b border-slate-600">
              <tr className="text-slate-300">
                <th className="text-left py-2">Asset</th>
                <th className="text-center py-2">Quantity</th>
                <th className="text-center py-2">Entry Price</th>
                <th className="text-center py-2">Current Price</th>
                <th className="text-center py-2">Position Value</th>
                <th className="text-right py-2">P&L</th>
              </tr>
            </thead>
            <tbody>
              {[
                { symbol: 'BTC', qty: 1.5, entry: 42000, current: 45234, pos: 67851, pnl: 4851 },
                { symbol: 'ETH', qty: 10, entry: 2400, current: 2450, pos: 24500, pnl: 500 },
                { symbol: 'AAPL', qty: 100, entry: 180, current: 185, pos: 18500, pnl: 500 },
              ].map((pos, idx) => (
                <tr key={idx} className="border-b border-slate-700 hover:bg-slate-700">
                  <td className="py-2 text-white">{pos.symbol}</td>
                  <td className="text-center text-slate-300">{pos.qty}</td>
                  <td className="text-center text-slate-300">${pos.entry.toLocaleString()}</td>
                  <td className="text-center text-slate-300">${pos.current.toLocaleString()}</td>
                  <td className="text-center text-white">${pos.pos.toLocaleString()}</td>
                  <td className={`text-right font-semibold ${pos.pnl >= 0 ? 'text-green-400' : 'text-red-400'}`}>
                    {pos.pnl >= 0 ? '?' : '?'} ${Math.abs(pos.pnl).toLocaleString()}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Simulation Controls */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-slate-800 p-6 rounded border border-slate-700">
          <h2 className="text-lg font-semibold text-white mb-4">Simulate Trade</h2>
          <div className="space-y-3">
            <input
              type="text"
              placeholder="Asset (e.g., BTC)"
              className="w-full bg-slate-700 text-white px-3 py-2 rounded"
            />
            <select className="w-full bg-slate-700 text-white px-3 py-2 rounded">
              <option>BUY</option>
              <option>SELL</option>
            </select>
            <input
              type="number"
              placeholder="Quantity"
              className="w-full bg-slate-700 text-white px-3 py-2 rounded"
            />
            <input
              type="number"
              placeholder="Price"
              className="w-full bg-slate-700 text-white px-3 py-2 rounded"
            />
            <button className="w-full bg-blue-600 text-white px-4 py-2 rounded hover:bg-blue-700">
              Simulate Trade
            </button>
          </div>
        </div>

        <div className="bg-slate-800 p-6 rounded border border-slate-700">
          <h2 className="text-lg font-semibold text-white mb-4">Portfolio Allocation</h2>
          <div className="space-y-2 text-slate-300 text-sm">
            <div className="flex justify-between">
              <span>Crypto</span>
              <span className="text-white font-semibold">65%</span>
            </div>
            <div className="bg-slate-600 h-2 rounded overflow-hidden">
              <div className="bg-blue-500 h-full" style={{ width: '65%' }}></div>
            </div>

            <div className="flex justify-between mt-4">
              <span>Equities</span>
              <span className="text-white font-semibold">25%</span>
            </div>
            <div className="bg-slate-600 h-2 rounded overflow-hidden">
              <div className="bg-green-500 h-full" style={{ width: '25%' }}></div>
            </div>

            <div className="flex justify-between mt-4">
              <span>Cash</span>
              <span className="text-white font-semibold">10%</span>
            </div>
            <div className="bg-slate-600 h-2 rounded overflow-hidden">
              <div className="bg-yellow-500 h-full" style={{ width: '10%' }}></div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
