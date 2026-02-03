import React, { useEffect, useState } from 'react';
import { MainLayout } from './layouts/MainLayout';
import { useAppState } from './store/app';

export const App: React.FC = () => {
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const { initializeApp } = useAppState();

  useEffect(() => {
    const init = async () => {
      try {
        // Check backend health
        const response = await fetch('http://localhost:8000/api/health');
        const health = await response.json();

        if (health.status !== 'ok') {
          throw new Error('Backend health check failed');
        }

        // Initialize app state
        await initializeApp();
        setLoading(false);
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Initialization failed');
        setLoading(false);
      }
    };

    init();
  }, [initializeApp]);

  if (loading) {
    return (
      <div className="flex items-center justify-center h-screen bg-slate-900">
        <div className="text-white text-center">
          <h1 className="text-3xl font-bold mb-4">ASPIRE</h1>
          <p className="text-slate-400">Initializing...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="flex items-center justify-center h-screen bg-slate-900">
        <div className="text-white text-center">
          <h1 className="text-3xl font-bold mb-4 text-red-500">ASPIRE</h1>
          <p className="text-slate-400">Error: {error}</p>
          <button
            onClick={() => window.location.reload()}
            className="mt-4 px-4 py-2 bg-blue-600 rounded hover:bg-blue-700"
          >
            Retry
          </button>
        </div>
      </div>
    );
  }

  return <MainLayout />;
};

export default App;
