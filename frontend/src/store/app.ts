import { create } from 'zustand';

interface AppState {
  isInitialized: boolean;
  isConnected: boolean;
  selectedAsset: string | null;
  
  // Methods
  initializeApp: () => Promise<void>;
  setSelectedAsset: (symbol: string | null) => void;
  setConnected: (connected: boolean) => void;
}

export const useAppState = create<AppState>((set) => ({
  isInitialized: false,
  isConnected: false,
  selectedAsset: null,
  
  initializeApp: async () => {
    try {
      // Check backend connection
      const response = await fetch('http://localhost:8000/api/health');
      const data = await response.json();
      
      if (data.status === 'ok') {
        set({ isInitialized: true, isConnected: true });
      } else {
        throw new Error('Backend health check failed');
      }
    } catch (error) {
      console.error('Initialization error:', error);
      set({ isConnected: false });
    }
  },
  
  setSelectedAsset: (symbol) => {
    set({ selectedAsset: symbol });
  },
  
  setConnected: (connected) => {
    set({ isConnected: connected });
  },
}));
