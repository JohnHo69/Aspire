import React from 'react';

interface SidebarProps {
  currentPage: string;
  onPageChange: (page: any) => void;
}

export const Sidebar: React.FC<SidebarProps> = ({ currentPage, onPageChange }) => {
  const menuItems = [
    { id: 'overview', label: 'Market Overview', icon: '??' },
    { id: 'media', label: 'Media Heatmap', icon: '??' },
    { id: 'ai', label: 'AI Insights', icon: '??' },
    { id: 'simulation', label: 'Simulation', icon: '??' },
  ];

  return (
    <div className="w-64 bg-slate-800 border-r border-slate-700 p-4">
      {/* Logo */}
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-white">ASPIRE</h1>
        <p className="text-xs text-slate-400 mt-1">Market Intelligence</p>
      </div>

      {/* Safety Badge */}
      <div className="mb-6 p-3 bg-green-900 border border-green-700 rounded">
        <p className="text-xs text-green-200 font-mono">
          ? SIMULATION ONLY<br/>
          ? NO REAL TRADING
        </p>
      </div>

      {/* Navigation Menu */}
      <nav className="space-y-2">
        {menuItems.map((item) => (
          <button
            key={item.id}
            onClick={() => onPageChange(item.id)}
            className={`w-full text-left px-4 py-3 rounded transition ${
              currentPage === item.id
                ? 'bg-blue-600 text-white'
                : 'text-slate-300 hover:bg-slate-700'
            }`}
          >
            <span className="mr-2">{item.icon}</span>
            {item.label}
          </button>
        ))}
      </nav>

      {/* Footer Info */}
      <div className="absolute bottom-4 left-4 right-4 text-xs text-slate-500 border-t border-slate-700 pt-4">
        <p>Desktop App v0.1.0</p>
        <p className="mt-1">Windows Only</p>
      </div>
    </div>
  );
};
