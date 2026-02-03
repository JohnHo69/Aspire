import React from 'react';

export const MediaHeatmap: React.FC = () => {
  return (
    <div>
      <h1 className="text-3xl font-bold text-white mb-6">Media Heatmap</h1>

      <div className="grid grid-cols-1 lg:grid-cols-4 gap-4 mb-6">
        <div className="bg-slate-800 p-4 rounded border border-slate-700">
          <p className="text-slate-400 text-sm">Total Mentions (24h)</p>
          <p className="text-2xl font-bold text-white mt-2">1,247</p>
        </div>
        <div className="bg-slate-800 p-4 rounded border border-slate-700">
          <p className="text-slate-400 text-sm">Avg Sentiment</p>
          <p className="text-2xl font-bold text-green-400 mt-2">+0.42</p>
        </div>
        <div className="bg-slate-800 p-4 rounded border border-slate-700">
          <p className="text-slate-400 text-sm">Top Source</p>
          <p className="text-2xl font-bold text-white mt-2">Twitter/X</p>
        </div>
        <div className="bg-slate-800 p-4 rounded border border-slate-700">
          <p className="text-slate-400 text-sm">Velocity</p>
          <p className="text-2xl font-bold text-red-400 mt-2">? +15%</p>
        </div>
      </div>

      {/* Heatmap Grid */}
      <div className="bg-slate-800 p-6 rounded border border-slate-700">
        <h2 className="text-lg font-semibold text-white mb-4">Asset × Source × Velocity</h2>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead className="border-b border-slate-600">
              <tr className="text-slate-300">
                <th className="text-left py-2">Asset</th>
                <th className="text-center py-2">Twitter</th>
                <th className="text-center py-2">Reddit</th>
                <th className="text-center py-2">News</th>
                <th className="text-right py-2">Total Velocity</th>
              </tr>
            </thead>
            <tbody>
              {[
                { asset: 'Bitcoin', twitter: 450, reddit: 120, news: 80, total: 650 },
                { asset: 'Ethereum', twitter: 380, reddit: 95, news: 60, total: 535 },
                { asset: 'Apple', twitter: 220, reddit: 45, news: 150, total: 415 },
              ].map((row, idx) => (
                <tr key={idx} className="border-b border-slate-700 hover:bg-slate-700">
                  <td className="py-2 text-white">{row.asset}</td>
                  <td className="text-center text-slate-300">{row.twitter}</td>
                  <td className="text-center text-slate-300">{row.reddit}</td>
                  <td className="text-center text-slate-300">{row.news}</td>
                  <td className="text-right text-white font-semibold">{row.total}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
