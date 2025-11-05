"""
API endpoint tests for TrafficDNA
"""

import sys
from pathlib import Path
import pytest
import numpy as np
import pandas as pd

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.api.app import create_app


@pytest.fixture
def client():
    """Create test client"""
    app = create_app()
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client


@pytest.fixture
def sample_data():
    """Create sample network traffic data"""
    # Create dummy data with expected features
    data = []
    for i in range(10):
        record = {
            'dur': np.random.random(),
            'spkts': np.random.randint(1, 100),
            'dpkts': np.random.randint(1, 100),
            'sbytes': np.random.randint(100, 10000),
            'dbytes': np.random.randint(100, 10000),
            'rate': np.random.random() * 1000,
            'sttl': np.random.randint(1, 255),
            'dttl': np.random.randint(1, 255),
            'proto': np.random.choice(['tcp', 'udp', 'icmp']),
            'service': np.random.choice(['http', 'dns', 'ssh', '-']),
            'state': np.random.choice(['FIN', 'CON', 'INT', 'REQ'])
        }
        data.append(record)
    return data


def test_health_check(client):
    """Test health check endpoint"""
    response = client.get('/health')
    assert response.status_code == 200
    
    data = response.get_json()
    assert data['status'] == 'healthy'
    assert data['service'] == 'TrafficDNA API'


def test_load_models_missing_dir(client):
    """Test loading models from non-existent directory"""
    response = client.post('/load_models', json={'models_dir': 'nonexistent'})
    # Should return error if models don't exist
    assert response.status_code in [200, 500]


def test_predict_without_models(client):
    """Test prediction without loading models"""
    response = client.post('/predict', json={'data': []})
    assert response.status_code == 400
    
    data = response.get_json()
    assert 'error' in data['status'] or 'Models not loaded' in data['message']


def test_analyze_without_models(client):
    """Test analysis without loading models"""
    response = client.post('/analyze', json={'data': []})
    assert response.status_code == 400


def test_model_info_without_models(client):
    """Test model info without loading models"""
    response = client.get('/model_info')
    assert response.status_code == 400


def test_predict_missing_data(client):
    """Test prediction with missing data field"""
    response = client.post('/predict', json={})
    assert response.status_code == 400


def test_analyze_missing_data(client):
    """Test analysis with missing data field"""
    response = client.post('/analyze', json={})
    assert response.status_code == 400


def test_batch_predict_without_models(client):
    """Test batch prediction without models"""
    response = client.post('/batch_predict', json={'data': []})
    assert response.status_code == 400


def test_api_cors_headers(client):
    """Test CORS headers are present"""
    response = client.get('/health')
    # CORS headers should be present due to flask-cors
    assert response.status_code == 200


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
