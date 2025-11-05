import React, { useState } from 'react';

function ModelInfo({ modelInfo }) {
  const [showModal, setShowModal] = useState(false);

  if (!modelInfo) return null;

  return (
    <>
      <button
        onClick={() => setShowModal(true)}
        className="text-sm text-primary-600 hover:text-primary-700 font-medium flex items-center space-x-1"
      >
        <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
        </svg>
        <span>Model Info</span>
      </button>

      {showModal && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center p-4 z-50">
          <div className="bg-white rounded-lg shadow-xl max-w-3xl w-full max-h-[90vh] overflow-y-auto">
            <div className="sticky top-0 bg-white border-b border-gray-200 px-6 py-4 flex items-center justify-between">
              <h3 className="text-lg font-semibold text-gray-900">
                Ensemble Model Information
              </h3>
              <button
                onClick={() => setShowModal(false)}
                className="text-gray-400 hover:text-gray-600"
              >
                <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                </svg>
              </button>
            </div>

            <div className="p-6 space-y-6">
              {/* Ensemble Configuration */}
              <div>
                <h4 className="font-semibold text-gray-900 mb-3">Ensemble Configuration</h4>
                <div className="bg-gray-50 rounded-lg p-4 space-y-2">
                  <div className="flex justify-between text-sm">
                    <span className="text-gray-600">Status:</span>
                    <span className="font-medium text-success-600">{modelInfo.ensemble.status}</span>
                  </div>
                  <div className="flex justify-between text-sm">
                    <span className="text-gray-600">Decision Threshold:</span>
                    <span className="font-medium text-gray-900">{modelInfo.ensemble.threshold}</span>
                  </div>
                </div>
              </div>

              {/* Model Weights */}
              <div>
                <h4 className="font-semibold text-gray-900 mb-3">Model Weights</h4>
                <div className="space-y-3">
                  <div>
                    <div className="flex justify-between text-sm mb-1">
                      <span className="text-purple-700 font-medium">Autoencoder</span>
                      <span className="text-gray-900 font-semibold">
                        {(modelInfo.ensemble.weights.autoencoder * 100).toFixed(0)}%
                      </span>
                    </div>
                    <div className="bg-gray-200 rounded-full h-2">
                      <div
                        className="bg-purple-500 h-2 rounded-full"
                        style={{ width: `${modelInfo.ensemble.weights.autoencoder * 100}%` }}
                      ></div>
                    </div>
                  </div>
                  <div>
                    <div className="flex justify-between text-sm mb-1">
                      <span className="text-blue-700 font-medium">Isolation Forest</span>
                      <span className="text-gray-900 font-semibold">
                        {(modelInfo.ensemble.weights.isolation_forest * 100).toFixed(0)}%
                      </span>
                    </div>
                    <div className="bg-gray-200 rounded-full h-2">
                      <div
                        className="bg-blue-500 h-2 rounded-full"
                        style={{ width: `${modelInfo.ensemble.weights.isolation_forest * 100}%` }}
                      ></div>
                    </div>
                  </div>
                  <div>
                    <div className="flex justify-between text-sm mb-1">
                      <span className="text-green-700 font-medium">DBSCAN</span>
                      <span className="text-gray-900 font-semibold">
                        {(modelInfo.ensemble.weights.dbscan * 100).toFixed(0)}%
                      </span>
                    </div>
                    <div className="bg-gray-200 rounded-full h-2">
                      <div
                        className="bg-green-500 h-2 rounded-full"
                        style={{ width: `${modelInfo.ensemble.weights.dbscan * 100}%` }}
                      ></div>
                    </div>
                  </div>
                </div>
              </div>

              {/* Individual Models */}
              <div>
                <h4 className="font-semibold text-gray-900 mb-3">Individual Models</h4>
                
                {/* Autoencoder */}
                <div className="bg-purple-50 border border-purple-200 rounded-lg p-4 mb-3">
                  <h5 className="font-semibold text-purple-900 mb-2">🧠 Autoencoder</h5>
                  <div className="grid grid-cols-2 gap-2 text-sm">
                    <div>
                      <span className="text-purple-700">Input Dimension:</span>
                      <span className="ml-2 font-medium">{modelInfo.autoencoder.input_dim}</span>
                    </div>
                    <div>
                      <span className="text-purple-700">Encoding Dimension:</span>
                      <span className="ml-2 font-medium">{modelInfo.autoencoder.encoding_dim}</span>
                    </div>
                    <div>
                      <span className="text-purple-700">Parameters:</span>
                      <span className="ml-2 font-medium">{modelInfo.autoencoder.total_parameters.toLocaleString()}</span>
                    </div>
                    <div>
                      <span className="text-purple-700">Threshold:</span>
                      <span className="ml-2 font-medium">{modelInfo.autoencoder.threshold?.toFixed(6)}</span>
                    </div>
                  </div>
                  <p className="text-xs text-purple-600 mt-2">
                    Learns normal traffic patterns and detects anomalies based on reconstruction error
                  </p>
                </div>

                {/* Isolation Forest */}
                <div className="bg-blue-50 border border-blue-200 rounded-lg p-4 mb-3">
                  <h5 className="font-semibold text-blue-900 mb-2">🌲 Isolation Forest</h5>
                  <div className="grid grid-cols-2 gap-2 text-sm">
                    <div>
                      <span className="text-blue-700">Estimators:</span>
                      <span className="ml-2 font-medium">{modelInfo.isolation_forest.n_estimators}</span>
                    </div>
                    <div>
                      <span className="text-blue-700">Max Samples:</span>
                      <span className="ml-2 font-medium">{modelInfo.isolation_forest.max_samples}</span>
                    </div>
                    <div>
                      <span className="text-blue-700">Contamination:</span>
                      <span className="ml-2 font-medium">{modelInfo.isolation_forest.contamination}</span>
                    </div>
                  </div>
                  <p className="text-xs text-blue-600 mt-2">
                    Isolates anomalies by randomly partitioning the feature space
                  </p>
                </div>

                {/* DBSCAN */}
                <div className="bg-green-50 border border-green-200 rounded-lg p-4">
                  <h5 className="font-semibold text-green-900 mb-2">🔍 DBSCAN</h5>
                  <div className="grid grid-cols-2 gap-2 text-sm">
                    <div>
                      <span className="text-green-700">Epsilon:</span>
                      <span className="ml-2 font-medium">{modelInfo.dbscan.eps}</span>
                    </div>
                    <div>
                      <span className="text-green-700">Min Samples:</span>
                      <span className="ml-2 font-medium">{modelInfo.dbscan.min_samples}</span>
                    </div>
                    <div>
                      <span className="text-green-700">Clusters Found:</span>
                      <span className="ml-2 font-medium">{modelInfo.dbscan.n_clusters}</span>
                    </div>
                    <div>
                      <span className="text-green-700">Noise Points:</span>
                      <span className="ml-2 font-medium">{modelInfo.dbscan.n_noise_points}</span>
                    </div>
                  </div>
                  <p className="text-xs text-green-600 mt-2">
                    Identifies outliers as points that don't belong to any dense cluster
                  </p>
                </div>
              </div>

              {/* How It Works */}
              <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
                <h4 className="font-semibold text-blue-900 mb-2">💡 How TrafficDNA Works</h4>
                <div className="text-sm text-blue-700 space-y-2">
                  <p>
                    <strong>1. Behavioral Learning:</strong> The autoencoder learns the "DNA" of normal network traffic 
                    by compressing and reconstructing legitimate connections.
                  </p>
                  <p>
                    <strong>2. Multi-Model Detection:</strong> Three complementary algorithms analyze traffic from 
                    different perspectives to catch various types of anomalies.
                  </p>
                  <p>
                    <strong>3. Ensemble Voting:</strong> Results are combined using weighted voting to produce 
                    a final anomaly score with high confidence.
                  </p>
                  <p>
                    <strong>4. Explainable Results:</strong> Feature importance analysis shows exactly why 
                    traffic was flagged as suspicious.
                  </p>
                </div>
              </div>
            </div>

            <div className="sticky bottom-0 bg-gray-50 border-t border-gray-200 px-6 py-4">
              <button
                onClick={() => setShowModal(false)}
                className="w-full bg-primary-600 hover:bg-primary-700 text-white font-semibold py-2 px-4 rounded-lg transition-colors"
              >
                Close
              </button>
            </div>
          </div>
        </div>
      )}
    </>
  );
}

export default ModelInfo;
