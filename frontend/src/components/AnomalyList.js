import React, { useState } from 'react';
import AttackBadge from './AttackBadge';
import ConfidenceMeter from './ConfidenceMeter';

function AnomalyList({ results }) {
  const [selectedAnomaly, setSelectedAnomaly] = useState(null);
  const [showDetails, setShowDetails] = useState(false);

  const anomalies = results.results.filter(item => item.is_anomaly);

  const handleViewDetails = (anomaly) => {
    setSelectedAnomaly(anomaly);
    setShowDetails(true);
  };

  const getScoreColor = (score) => {
    if (score >= 0.8) return 'text-danger-700 bg-danger-100';
    if (score >= 0.6) return 'text-orange-700 bg-orange-100';
    return 'text-yellow-700 bg-yellow-100';
  };

  const getScoreLabel = (score) => {
    if (score >= 0.8) return 'Critical';
    if (score >= 0.6) return 'High';
    return 'Medium';
  };

  return (
    <div className="space-y-4">
      {/* Anomaly List */}
      <div className="overflow-x-auto">
        <table className="min-w-full divide-y divide-gray-200">
          <thead className="bg-gray-50">
            <tr>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Sample #
              </th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Attack Type
              </th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Severity
              </th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Anomaly Score
              </th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Model Votes
              </th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Actions
              </th>
            </tr>
          </thead>
          <tbody className="bg-white divide-y divide-gray-200">
            {anomalies.slice(0, 50).map((anomaly) => (
              <tr key={anomaly.sample_index} className="hover:bg-gray-50">
                <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                  #{anomaly.sample_index}
                </td>
                <td className="px-6 py-4 whitespace-nowrap">
                  <AttackBadge 
                    attackType={anomaly.attack_classification?.attack_type || 'Unknown'}
                    severity={anomaly.attack_classification?.severity || 'low'}
                  />
                </td>
                <td className="px-6 py-4 whitespace-nowrap">
                  <span className={`px-2 py-1 text-xs font-semibold rounded-full ${getScoreColor(anomaly.anomaly_score)}`}>
                    {getScoreLabel(anomaly.anomaly_score)}
                  </span>
                </td>
                <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                  {anomaly.anomaly_score.toFixed(4)}
                </td>
                <td className="px-6 py-4 whitespace-nowrap text-sm">
                  <div className="flex space-x-1">
                    {anomaly.model_votes.autoencoder && (
                      <span className="px-2 py-1 bg-purple-100 text-purple-700 text-xs rounded" title="Autoencoder">
                        AE
                      </span>
                    )}
                    {anomaly.model_votes.isolation_forest && (
                      <span className="px-2 py-1 bg-blue-100 text-blue-700 text-xs rounded" title="Isolation Forest">
                        IF
                      </span>
                    )}
                    {anomaly.model_votes.dbscan && (
                      <span className="px-2 py-1 bg-green-100 text-green-700 text-xs rounded" title="DBSCAN">
                        DB
                      </span>
                    )}
                  </div>
                </td>
                <td className="px-6 py-4 whitespace-nowrap text-sm">
                  <button
                    onClick={() => handleViewDetails(anomaly)}
                    className="text-primary-600 hover:text-primary-900 font-medium"
                  >
                    View Details
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {anomalies.length > 50 && (
        <div className="text-center text-sm text-gray-500">
          Showing first 50 of {anomalies.length} anomalies
        </div>
      )}

      {/* Details Modal */}
      {showDetails && selectedAnomaly && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center p-4 z-50">
          <div className="bg-white rounded-lg shadow-xl max-w-4xl w-full max-h-[90vh] overflow-y-auto">
            <div className="sticky top-0 bg-white border-b border-gray-200 px-6 py-4 flex items-center justify-between">
              <h3 className="text-lg font-semibold text-gray-900">
                Anomaly Details - Sample #{selectedAnomaly.sample_index}
              </h3>
              <button
                onClick={() => setShowDetails(false)}
                className="text-gray-400 hover:text-gray-600"
              >
                <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                </svg>
              </button>
            </div>

            <div className="p-6 space-y-6">
              {/* Overview */}
              <div className="bg-danger-50 border border-danger-200 rounded-lg p-4">
                <h4 className="font-semibold text-danger-900 mb-4">⚠️ Anomaly Detected</h4>
                <div className="grid grid-cols-2 gap-6 mb-4">
                  <div>
                    <AttackBadge 
                      attackType={selectedAnomaly.attack_classification?.attack_type || 'Unknown'}
                      severity={selectedAnomaly.attack_classification?.severity || 'low'}
                    />
                    <p className="text-xs text-gray-600 mt-2">
                      {selectedAnomaly.attack_classification?.description || 'Suspicious activity detected'}
                    </p>
                  </div>
                  <div>
                    <span className="text-sm text-danger-700">Severity:</span>
                    <span className={`font-semibold ml-2 px-2 py-1 rounded ${getScoreColor(selectedAnomaly.anomaly_score)}`}>
                      {getScoreLabel(selectedAnomaly.anomaly_score)}
                    </span>
                  </div>
                </div>
                <div className="space-y-3">
                  <ConfidenceMeter 
                    score={selectedAnomaly.anomaly_score} 
                    label="Anomaly Confidence"
                  />
                  {selectedAnomaly.attack_classification?.confidence && (
                    <ConfidenceMeter 
                      score={selectedAnomaly.attack_classification.confidence} 
                      label="Attack Type Confidence"
                    />
                  )}
                </div>
              </div>

              {/* Model Scores */}
              <div>
                <h4 className="font-semibold text-gray-900 mb-3">Model Scores</h4>
                <div className="grid grid-cols-3 gap-4">
                  <div className="bg-purple-50 border border-purple-200 rounded-lg p-4">
                    <div className="text-sm text-purple-700 mb-1">Autoencoder</div>
                    <div className="text-2xl font-bold text-purple-900">
                      {selectedAnomaly.model_scores.autoencoder.toFixed(3)}
                    </div>
                    <div className="text-xs text-purple-600 mt-1">
                      {selectedAnomaly.model_votes.autoencoder ? '✓ Flagged' : '○ Normal'}
                    </div>
                  </div>
                  <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
                    <div className="text-sm text-blue-700 mb-1">Isolation Forest</div>
                    <div className="text-2xl font-bold text-blue-900">
                      {selectedAnomaly.model_scores.isolation_forest.toFixed(3)}
                    </div>
                    <div className="text-xs text-blue-600 mt-1">
                      {selectedAnomaly.model_votes.isolation_forest ? '✓ Flagged' : '○ Normal'}
                    </div>
                  </div>
                  <div className="bg-green-50 border border-green-200 rounded-lg p-4">
                    <div className="text-sm text-green-700 mb-1">DBSCAN</div>
                    <div className="text-2xl font-bold text-green-900">
                      {selectedAnomaly.model_scores.dbscan.toFixed(3)}
                    </div>
                    <div className="text-xs text-green-600 mt-1">
                      {selectedAnomaly.model_votes.dbscan ? '✓ Flagged' : '○ Normal'}
                    </div>
                  </div>
                </div>
              </div>

              {/* Top Suspicious Features */}
              <div>
                <h4 className="font-semibold text-gray-900 mb-3">Top Suspicious Features</h4>
                <div className="bg-gray-50 rounded-lg p-4">
                  <div className="space-y-2">
                    {selectedAnomaly.explanation.top_suspicious_features.slice(0, 10).map((feature, idx) => (
                      <div key={idx} className="flex items-center">
                        <div className="w-48 text-sm text-gray-700 font-medium truncate">
                          {feature.feature}
                        </div>
                        <div className="flex-1 mx-4">
                          <div className="bg-gray-200 rounded-full h-2">
                            <div
                              className="bg-danger-500 h-2 rounded-full"
                              style={{ width: `${feature.importance * 100}%` }}
                            ></div>
                          </div>
                        </div>
                        <div className="w-20 text-sm text-gray-600 text-right">
                          {(feature.importance * 100).toFixed(1)}%
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
                <p className="text-sm text-gray-600 mt-2">
                  These features contributed most to the anomaly detection. Higher values indicate more unusual behavior.
                </p>
              </div>

              {/* Explanation */}
              <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
                <h4 className="font-semibold text-blue-900 mb-2">💡 What This Means</h4>
                <p className="text-sm text-blue-700">
                  This network connection was flagged as anomalous by {
                    Object.values(selectedAnomaly.model_votes).filter(v => v).length
                  } out of 3 detection models. The ensemble score of {selectedAnomaly.anomaly_score.toFixed(4)} 
                  indicates {getScoreLabel(selectedAnomaly.anomaly_score).toLowerCase()} confidence that this 
                  traffic is suspicious and warrants investigation.
                </p>
              </div>
            </div>

            <div className="sticky bottom-0 bg-gray-50 border-t border-gray-200 px-6 py-4">
              <button
                onClick={() => setShowDetails(false)}
                className="w-full bg-gray-600 hover:bg-gray-700 text-white font-semibold py-2 px-4 rounded-lg transition-colors"
              >
                Close
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default AnomalyList;
