import React, { useState, useEffect } from 'react';
import Dashboard from './components/Dashboard';
import ModelInfo from './components/ModelInfo';
import { loadModels, getModelInfo } from './services/api';

function App() {
  const [modelsLoaded, setModelsLoaded] = useState(false);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [modelInfo, setModelInfo] = useState(null);

  useEffect(() => {
    // Check if models are loaded on startup
    checkModels();
  }, []);

  const checkModels = async () => {
    try {
      const info = await getModelInfo();
      setModelInfo(info.model_info);
      setModelsLoaded(true);
      setError(null);
    } catch (err) {
      // Models not loaded yet
      setModelsLoaded(false);
    } finally {
      setLoading(false);
    }
  };

  const handleLoadModels = async () => {
    setLoading(true);
    setError(null);
    
    try {
      const result = await loadModels();
      setModelInfo(result.model_info);
      setModelsLoaded(true);
    } catch (err) {
      setError(err.message || 'Failed to load models');
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-16 w-16 border-b-2 border-primary-600 mx-auto mb-4"></div>
          <p className="text-gray-600 text-lg">Loading TrafficDNA...</p>
        </div>
      </div>
    );
  }

  if (!modelsLoaded) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 flex items-center justify-center p-4">
        <div className="bg-white rounded-lg shadow-xl p-8 max-w-2xl w-full">
          <div className="text-center mb-8">
            <h1 className="text-4xl font-bold text-gray-900 mb-2">
              🧬 TrafficDNA
            </h1>
            <p className="text-gray-600">
              Behavioral Network Profiling System
            </p>
          </div>

          {error && (
            <div className="bg-danger-50 border border-danger-200 text-danger-700 px-4 py-3 rounded mb-6">
              <p className="font-medium">Error loading models</p>
              <p className="text-sm">{error}</p>
            </div>
          )}

          <div className="bg-blue-50 border border-blue-200 rounded-lg p-6 mb-6">
            <h2 className="text-lg font-semibold text-gray-900 mb-2">
              Models Not Loaded
            </h2>
            <p className="text-gray-600 mb-4">
              TrafficDNA requires trained models to detect anomalies. 
              Please load the models to continue.
            </p>
            <ul className="text-sm text-gray-600 space-y-1 mb-4">
              <li>• Autoencoder for reconstruction-based detection</li>
              <li>• Isolation Forest for outlier detection</li>
              <li>• DBSCAN for cluster-based detection</li>
            </ul>
          </div>

          <button
            onClick={handleLoadModels}
            disabled={loading}
            className="w-full bg-primary-600 hover:bg-primary-700 text-white font-semibold py-3 px-6 rounded-lg transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {loading ? 'Loading Models...' : 'Load Models'}
          </button>

          <p className="text-sm text-gray-500 text-center mt-4">
            Make sure models are trained and saved in the models/ directory
          </p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
      {/* Header */}
      <header className="bg-white shadow-sm border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-3">
              <div className="text-3xl">🧬</div>
              <div>
                <h1 className="text-2xl font-bold text-gray-900">
                  TrafficDNA
                </h1>
                <p className="text-sm text-gray-600">
                  Behavioral Network Profiling System
                </p>
              </div>
            </div>
            
            <div className="flex items-center space-x-4">
              <div className="flex items-center space-x-2">
                <div className="h-2 w-2 bg-success-500 rounded-full animate-pulse"></div>
                <span className="text-sm text-gray-600">Models Loaded</span>
              </div>
              <ModelInfo modelInfo={modelInfo} />
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <Dashboard />
      </main>

      {/* Footer */}
      <footer className="bg-white border-t border-gray-200 mt-12">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <p className="text-center text-gray-600 text-sm">
            TrafficDNA - Data Mining and Cybersecurity Project © 2025
          </p>
        </div>
      </footer>
    </div>
  );
}

export default App;
