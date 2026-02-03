import React, { useState } from 'react';
import { Sidebar } from '../components/Sidebar';
import { MarketOverview } from '../pages/MarketOverview';
import { MediaHeatmap } from '../pages/MediaHeatmap';
import { AIInsights } from '../pages/AIInsights';
import { AssetDetail } from '../pages/AssetDetail';
import { SimulationDashboard } from '../pages/SimulationDashboard';

type PageType = 'overview' | 'media' | 'ai' | 'asset' | 'simulation';

export const MainLayout: React.FC = () => {
  const [currentPage, setCurrentPage] = useState<PageType>('overview');
  const [selectedAsset, setSelectedAsset] = useState<string | null>(null);

  const handleAssetSelect = (symbol: string) => {
    setSelectedAsset(symbol);
    setCurrentPage('asset');
  };

  const renderPage = () => {
    switch (currentPage) {
      case 'overview':
        return <MarketOverview onAssetSelect={handleAssetSelect} />;
      case 'media':
        return <MediaHeatmap />;
      case 'ai':
        return <AIInsights />;
      case 'asset':
        return selectedAsset ? <AssetDetail symbol={selectedAsset} /> : <MarketOverview onAssetSelect={handleAssetSelect} />;
      case 'simulation':
        return <SimulationDashboard />;
      default:
        return <MarketOverview onAssetSelect={handleAssetSelect} />;
    }
  };

  return (
    <div className="flex h-screen bg-slate-900">
      {/* Sidebar Navigation */}
      <Sidebar currentPage={currentPage} onPageChange={setCurrentPage} />

      {/* Main Content Area */}
      <div className="flex-1 overflow-auto">
        <div className="p-6">
          {renderPage()}
        </div>
      </div>
    </div>
  );
};
