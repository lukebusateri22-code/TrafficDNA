import React from 'react';

function Statistics({ results }) {
  const anomalyRate = results.n_samples > 0 
    ? ((results.n_anomalies / results.n_samples) * 100).toFixed(2)
    : 0;

  const stats = [
    {
      label: 'Total Samples',
      value: results.n_samples.toLocaleString(),
      icon: '📊',
      color: 'blue'
    },
    {
      label: 'Anomalies Detected',
      value: results.n_anomalies.toLocaleString(),
      icon: '⚠️',
      color: results.n_anomalies > 0 ? 'danger' : 'success'
    },
    {
      label: 'Anomaly Rate',
      value: `${anomalyRate}%`,
      icon: '📈',
      color: anomalyRate > 10 ? 'danger' : anomalyRate > 5 ? 'yellow' : 'success'
    },
    {
      label: 'Normal Traffic',
      value: (results.n_samples - results.n_anomalies).toLocaleString(),
      icon: '✅',
      color: 'success'
    }
  ];

  const getColorClasses = (color) => {
    const colors = {
      blue: 'bg-blue-50 border-blue-200 text-blue-700',
      danger: 'bg-danger-50 border-danger-200 text-danger-700',
      success: 'bg-success-50 border-success-200 text-success-700',
      yellow: 'bg-yellow-50 border-yellow-200 text-yellow-700'
    };
    return colors[color] || colors.blue;
  };

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
      {stats.map((stat, index) => (
        <div
          key={index}
          className={`border rounded-lg p-6 ${getColorClasses(stat.color)} card-hover`}
        >
          <div className="flex items-center justify-between mb-2">
            <span className="text-2xl">{stat.icon}</span>
            {stat.label === 'Anomalies Detected' && results.n_anomalies > 0 && (
              <span className="anomaly-pulse">
                <svg className="w-5 h-5" fill="currentColor" viewBox="0 0 20 20">
                  <path fillRule="evenodd" d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z" clipRule="evenodd" />
                </svg>
              </span>
            )}
          </div>
          <div className="text-3xl font-bold mb-1">{stat.value}</div>
          <div className="text-sm font-medium opacity-75">{stat.label}</div>
        </div>
      ))}
    </div>
  );
}

export default Statistics;
