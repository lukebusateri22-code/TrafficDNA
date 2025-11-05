import React, { useMemo } from 'react';
import { ScatterChart, Scatter, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';

function TrafficVisualization({ results }) {
  const chartData = useMemo(() => {
    if (!results || !results.results) return [];
    
    return results.results.map((item, index) => ({
      x: item.pca_coordinates[0],
      y: item.pca_coordinates[1],
      isAnomaly: item.is_anomaly,
      score: item.anomaly_score,
      index: index
    }));
  }, [results]);

  const normalData = chartData.filter(d => !d.isAnomaly);
  const anomalyData = chartData.filter(d => d.isAnomaly);

  const CustomTooltip = ({ active, payload }) => {
    if (active && payload && payload.length) {
      const data = payload[0].payload;
      return (
        <div className="bg-white border border-gray-300 rounded-lg shadow-lg p-3">
          <p className="font-semibold text-gray-900 mb-1">
            Sample #{data.index}
          </p>
          <p className={`text-sm ${data.isAnomaly ? 'text-danger-600' : 'text-success-600'}`}>
            {data.isAnomaly ? '⚠️ Anomaly' : '✓ Normal'}
          </p>
          <p className="text-sm text-gray-600">
            Score: {data.score.toFixed(4)}
          </p>
          <p className="text-xs text-gray-500 mt-1">
            PCA: ({data.x.toFixed(2)}, {data.y.toFixed(2)})
          </p>
        </div>
      );
    }
    return null;
  };

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <div className="flex items-center space-x-4">
          <div className="flex items-center space-x-2">
            <div className="w-3 h-3 bg-success-500 rounded-full"></div>
            <span className="text-sm text-gray-600">Normal ({normalData.length})</span>
          </div>
          <div className="flex items-center space-x-2">
            <div className="w-3 h-3 bg-danger-500 rounded-full"></div>
            <span className="text-sm text-gray-600">Anomaly ({anomalyData.length})</span>
          </div>
        </div>
        <div className="text-sm text-gray-500">
          2D PCA projection of {chartData.length} samples
        </div>
      </div>

      <ResponsiveContainer width="100%" height={500}>
        <ScatterChart margin={{ top: 20, right: 20, bottom: 20, left: 20 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
          <XAxis 
            type="number" 
            dataKey="x" 
            name="PC1" 
            label={{ value: 'Principal Component 1', position: 'insideBottom', offset: -10 }}
            stroke="#6b7280"
          />
          <YAxis 
            type="number" 
            dataKey="y" 
            name="PC2" 
            label={{ value: 'Principal Component 2', angle: -90, position: 'insideLeft' }}
            stroke="#6b7280"
          />
          <Tooltip content={<CustomTooltip />} />
          <Legend />
          
          {/* Normal traffic */}
          <Scatter 
            name="Normal Traffic" 
            data={normalData} 
            fill="#22c55e"
            opacity={0.6}
          />
          
          {/* Anomalies */}
          <Scatter 
            name="Anomalies" 
            data={anomalyData} 
            fill="#ef4444"
            opacity={0.8}
            shape="star"
          />
        </ScatterChart>
      </ResponsiveContainer>

      <div className="bg-gray-50 rounded-lg p-4">
        <h4 className="text-sm font-semibold text-gray-900 mb-2">About this visualization</h4>
        <p className="text-sm text-gray-600">
          This scatter plot shows network traffic projected into 2D space using Principal Component Analysis (PCA). 
          Normal traffic (green circles) clusters together, while anomalies (red stars) appear as outliers. 
          The further a point is from the normal cluster, the more suspicious it is.
        </p>
      </div>
    </div>
  );
}

export default TrafficVisualization;
