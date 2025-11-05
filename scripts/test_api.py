"""
Test the Flask API endpoints
"""

import requests
import json
import pandas as pd
import sys
from pathlib import Path

API_BASE_URL = "http://localhost:5000"


def test_health():
    """Test health check endpoint"""
    print("\n" + "="*60)
    print("Testing /health endpoint...")
    print("="*60)
    
    response = requests.get(f"{API_BASE_URL}/health")
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    return response.status_code == 200


def test_load_models():
    """Test model loading endpoint"""
    print("\n" + "="*60)
    print("Testing /load_models endpoint...")
    print("="*60)
    
    data = {"models_dir": "models"}
    response = requests.post(f"{API_BASE_URL}/load_models", json=data)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    return response.status_code == 200


def test_model_info():
    """Test model info endpoint"""
    print("\n" + "="*60)
    print("Testing /model_info endpoint...")
    print("="*60)
    
    response = requests.get(f"{API_BASE_URL}/model_info")
    print(f"Status Code: {response.status_code}")
    result = response.json()
    
    if response.status_code == 200:
        print(f"Model Info:")
        print(f"  - Models: {', '.join(result['model_info']['models'])}")
        print(f"  - Ensemble Weights: {result['model_info']['ensemble_weights']}")
        print(f"  - Number of Features: {result['model_info']['n_features']}")
        print(f"  - Sample Features: {', '.join(result['model_info']['feature_names'][:5])}...")
    else:
        print(f"Response: {json.dumps(result, indent=2)}")
    
    return response.status_code == 200


def test_predict_with_sample():
    """Test prediction with sample data"""
    print("\n" + "="*60)
    print("Testing /predict endpoint with sample data...")
    print("="*60)
    
    # Load a few samples from test data
    test_data_path = Path("data/processed/test.csv")
    
    if not test_data_path.exists():
        print("❌ Test data not found. Skipping prediction test.")
        return False
    
    # Load first 10 samples
    df = pd.read_csv(test_data_path, nrows=10)
    
    # Remove target columns
    if 'label' in df.columns:
        actual_labels = df['label'].values
        df = df.drop(columns=['label', 'attack_cat'], errors='ignore')
    else:
        actual_labels = None
    
    # Convert to dict format
    data = {
        "data": df.to_dict(orient='records')
    }
    
    print(f"Sending {len(data['data'])} samples for prediction...")
    
    response = requests.post(f"{API_BASE_URL}/predict", json=data)
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        print(f"\nPrediction Results:")
        print(f"  - Total Samples: {result['n_samples']}")
        print(f"  - Anomalies Detected: {result['n_anomalies']}")
        print(f"  - Anomaly Rate: {result['n_anomalies']/result['n_samples']*100:.1f}%")
        print(f"\nPredictions: {result['predictions']}")
        print(f"Anomaly Scores: {[f'{s:.3f}' for s in result['scores']]}")
        
        if actual_labels is not None:
            print(f"\nActual Labels: {actual_labels.tolist()}")
            correct = sum([p == a for p, a in zip(result['predictions'], actual_labels)])
            print(f"Accuracy: {correct}/{len(actual_labels)} ({correct/len(actual_labels)*100:.1f}%)")
    else:
        print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    return response.status_code == 200


def test_analyze():
    """Test analysis endpoint with detailed explanations"""
    print("\n" + "="*60)
    print("Testing /analyze endpoint...")
    print("="*60)
    
    # Load a few samples
    test_data_path = Path("data/processed/test.csv")
    
    if not test_data_path.exists():
        print("❌ Test data not found. Skipping analysis test.")
        return False
    
    # Load first 3 samples for detailed analysis
    df = pd.read_csv(test_data_path, nrows=3)
    df = df.drop(columns=['label', 'attack_cat'], errors='ignore')
    
    data = {
        "data": df.to_dict(orient='records'),
        "top_n_features": 5
    }
    
    print(f"Sending {len(data['data'])} samples for detailed analysis...")
    
    response = requests.post(f"{API_BASE_URL}/analyze", json=data)
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        print(f"\nAnalysis Results:")
        print(f"  - Total Samples: {result['n_samples']}")
        print(f"  - Anomalies: {result['n_anomalies']}")
        print(f"  - Ensemble Weights: {result['ensemble_weights']}")
        
        # Show first sample details
        if result['results']:
            sample = result['results'][0]
            print(f"\n📊 Sample 0 Details:")
            print(f"  - Is Anomaly: {sample['is_anomaly']}")
            print(f"  - Anomaly Score: {sample['anomaly_score']:.3f}")
            print(f"  - Model Votes:")
            for model, vote in sample['model_votes'].items():
                score = sample['model_scores'][model]
                print(f"    • {model}: {vote} (score: {score:.3f})")
            
            print(f"  - Top Contributing Features:")
            for feat in sample['explanation']['top_features'][:3]:
                print(f"    • {feat['feature']}: {feat['importance']:.3f}")
    else:
        print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    return response.status_code == 200


def main():
    """Run all API tests"""
    print("\n" + "🧪 "*20)
    print("TrafficDNA API Test Suite")
    print("🧪 "*20)
    
    tests = [
        ("Health Check", test_health),
        ("Load Models", test_load_models),
        ("Model Info", test_model_info),
        ("Predict", test_predict_with_sample),
        ("Analyze", test_analyze)
    ]
    
    results = {}
    
    for test_name, test_func in tests:
        try:
            results[test_name] = test_func()
        except requests.exceptions.ConnectionError:
            print(f"\n❌ Connection Error: API server not running at {API_BASE_URL}")
            print("Please start the API server first:")
            print("  python scripts/start_api.py")
            sys.exit(1)
        except Exception as e:
            print(f"\n❌ Error in {test_name}: {e}")
            results[test_name] = False
    
    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    
    for test_name, passed in results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status} - {test_name}")
    
    total = len(results)
    passed = sum(results.values())
    print(f"\nTotal: {passed}/{total} tests passed ({passed/total*100:.0f}%)")
    
    if passed == total:
        print("\n🎉 All tests passed! API is working correctly.")
    else:
        print("\n⚠️  Some tests failed. Please check the errors above.")
    
    print("="*60)


if __name__ == '__main__':
    main()
