import React, { useState } from 'react';
import FileUpload from './FileUpload';
import TrafficVisualization from './TrafficVisualization';
// import Visualization3D from './Visualization3D';
import AnomalyList from './AnomalyList';
import Statistics from './Statistics';
import { exportToPDF } from '../utils/pdfExport';

function Dashboard() {
  const [analysisResults, setAnalysisResults] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleAnalysisComplete = (results) => {
    setAnalysisResults(results);
    setError(null);
  };

  const handleError = (errorMessage) => {
    setError(errorMessage);
    setAnalysisResults(null);
  };

  const handleLoading = (isLoading) => {
    setLoading(isLoading);
  };

  const handleExportPDF = () => {
    if (analysisResults && analysisResults.results) {
      exportToPDF(analysisResults.results, analysisResults.attack_statistics);
    }
  };

  return (
    <div className="space-y-6">
      {/* File Upload Section */}
      <div className="bg-white rounded-lg shadow-md p-6">
        <h2 className="text-xl font-semibold text-gray-900 mb-4">
          Upload Network Traffic Data
        </h2>
        <FileUpload
          onAnalysisComplete={handleAnalysisComplete}
          onError={handleError}
          onLoading={handleLoading}
        />
      </div>

      {/* Error Display */}
      {error && (
        <div className="bg-danger-50 border border-danger-200 text-danger-700 px-4 py-3 rounded-lg fade-in">
          <div className="flex items-center">
            <svg className="w-5 h-5 mr-2" fill="currentColor" viewBox="0 0 20 20">
              <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clipRule="evenodd" />
            </svg>
            <div>
              <p className="font-medium">Analysis Error</p>
              <p className="text-sm">{error}</p>
            </div>
          </div>
        </div>
      )}

      {/* Loading State */}
      {loading && (
        <div className="bg-white rounded-lg shadow-md p-8 text-center fade-in">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mx-auto mb-4"></div>
          <p className="text-gray-600">Analyzing network traffic...</p>
          <p className="text-sm text-gray-500 mt-2">This may take a few moments</p>
        </div>
      )}

      {/* Results Display */}
      {analysisResults && !loading && (
        <div className="space-y-6 fade-in">
          {/* Export Button */}
          <div className="flex justify-end">
            <button
              onClick={handleExportPDF}
              className="bg-blue-600 hover:bg-blue-700 text-white px-6 py-2 rounded-lg font-medium transition-colors duration-200 flex items-center space-x-2"
            >
              <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 10v6m0 0l-3-3m3 3l3-3m2 8H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
              </svg>
              <span>Export to PDF</span>
            </button>
          </div>

          {/* Statistics Cards */}
          <Statistics results={analysisResults} />

          {/* Visualization */}
          <div className="bg-white rounded-lg shadow-md p-6">
            <h2 className="text-xl font-semibold text-gray-900 mb-4">
              Traffic Visualization (PCA 2D Projection)
            </h2>
            <TrafficVisualization results={analysisResults} />
          </div>

          {/* Anomaly Details */}
          {analysisResults.n_anomalies > 0 && (
            <div className="bg-white rounded-lg shadow-md p-6">
              <h2 className="text-xl font-semibold text-gray-900 mb-4">
                Detected Anomalies
              </h2>
              <AnomalyList results={analysisResults} />
            </div>
          )}

          {/* No Anomalies Message */}
          {analysisResults.n_anomalies === 0 && (
            <div className="bg-success-50 border border-success-200 rounded-lg p-6 text-center">
              <svg className="w-16 h-16 text-success-500 mx-auto mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
              <h3 className="text-lg font-semibold text-success-900 mb-2">
                All Clear!
              </h3>
              <p className="text-success-700">
                No anomalies detected in the analyzed traffic. All connections appear normal.
              </p>
            </div>
          )}
        </div>
      )}

      {/* Empty State */}
      {!analysisResults && !loading && !error && (
        <div className="bg-white rounded-lg shadow-md p-12 text-center">
          <div className="text-6xl mb-4">🔍</div>
          <h3 className="text-xl font-semibold text-gray-900 mb-2">
            Ready to Analyze Network Traffic
          </h3>
          <p className="text-gray-600 mb-4">
            Upload a CSV file containing network connection data to detect anomalies
          </p>
          <div className="text-sm text-gray-500 space-y-1">
            <p>• Supports UNSW-NB15 format</p>
            <p>• Real-time anomaly detection</p>
            <p>• Explainable AI results</p>
          </div>
        </div>
      )}
    </div>
  );
}

export default Dashboard;
