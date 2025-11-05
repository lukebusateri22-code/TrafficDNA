import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:5555';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Health check
export const healthCheck = async () => {
  const response = await api.get('/health');
  return response.data;
};

// Load models
export const loadModels = async (modelsDir = 'models') => {
  const response = await api.post('/load_models', { models_dir: modelsDir });
  return response.data;
};

// Get model information
export const getModelInfo = async () => {
  const response = await api.get('/model_info');
  return response.data;
};

// Predict anomalies
export const predictAnomalies = async (data) => {
  const response = await api.post('/predict', { data });
  return response.data;
};

// Analyze with explanations
export const analyzeTraffic = async (data, topNFeatures = 10) => {
  const response = await api.post('/analyze', { 
    data, 
    top_n_features: topNFeatures 
  });
  return response.data;
};

// Batch predict
export const batchPredict = async (data, batchSize = 1000) => {
  const response = await api.post('/batch_predict', { 
    data, 
    batch_size: batchSize 
  });
  return response.data;
};

export default api;
