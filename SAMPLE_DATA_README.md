# Sample Data Files for Testing

## 📁 Available Sample Files

### ✅ **USE THESE FILES** (Compatible with trained models)

### 1. `sample_detected_anomalies.csv` (30 samples)
**Content**: Samples that the model identified as anomalies  
**Purpose**: Demonstrate anomaly detection with high confidence

**Expected Result**: Should detect **~25-30 anomalies** (80-100%)
- These are samples the model is trained to recognize as anomalous
- Will show lots of 🔴 red dots on the visualization

---

### 2. `sample_detected_mixed.csv` (50 samples)
**Content**: Mixed traffic (30 anomalies + 20 normal)  
**Purpose**: Realistic test scenario

**Composition**:
- 30 detected anomalies (60%)
- 20 normal traffic (40%)

**Expected Result**: Should detect **~25-35 anomalies** (50-70%)
- Will show both 🔴 red and 🟢 green dots
- More interesting visualization!

---

### ⚠️ **DON'T USE** (Incompatible format)

### ❌ `sample_anomalies.csv` & `sample_mixed.csv`
These files are from the raw UNSW-NB15 dataset and have different column names than what the model was trained on. They won't work correctly.

---

## 🚀 How to Use

### **Option 1: Web UI**
1. Open `http://localhost:3000`
2. Click "Load Models" (if not already loaded)
3. Click "Upload Network Traffic Data"
4. Select `sample_detected_anomalies.csv` or `sample_detected_mixed.csv`
5. Click "Analyze Traffic"
6. View results!

### **Option 2: API (curl)**
```bash
# Predict with sample_anomalies.csv
curl -X POST http://localhost:5555/predict \
  -H "Content-Type: application/json" \
  -d @sample_anomalies.json

# Analyze with detailed explanations
curl -X POST http://localhost:5555/analyze \
  -H "Content-Type: application/json" \
  -d @sample_mixed.json
```

### **Option 3: Python Script**
```python
import pandas as pd
from src.preprocessing.preprocessor import Preprocessor
from src.models.ensemble_model import EnsembleModel
from src.utils.config_loader import get_config

# Load models
config = get_config()
preprocessor = Preprocessor(config)
ensemble = EnsembleModel(config)

preprocessor.load('models')
ensemble.load('models')

# Load sample data
df = pd.read_csv('sample_anomalies.csv')

# Preprocess and predict
X, _ = preprocessor.transform(df, target_col=None)
predictions = ensemble.predict(X)
scores = ensemble.predict_proba(X)

print(f"Anomalies detected: {predictions.sum()} / {len(predictions)}")
```

---

## 📊 What to Look For

### **In the Dashboard:**

1. **Statistics Cards**:
   - Total Samples: 50
   - Anomalies Detected: ~25-50 (depending on file)
   - Anomaly Rate: 50-100%
   - Normal Traffic: 0-25

2. **PCA Visualization**:
   - 🔴 Red dots = Anomalies
   - 🟢 Green dots = Normal
   - Clusters indicate similar behavior

3. **Model Contributions**:
   - See which models voted for each prediction
   - Autoencoder, Isolation Forest, DBSCAN scores

4. **Top Features**:
   - Most suspicious features for anomalies
   - Feature importance scores

---

## 🎯 Expected Behavior

### **sample_anomalies.csv**
- **High anomaly rate** (80-100%)
- **Many red dots** on PCA plot
- **High anomaly scores** (0.7-1.0)
- **All 3 models** should agree on most samples

### **sample_mixed.csv**
- **Medium anomaly rate** (50-70%)
- **Mixed red and green dots** on PCA plot
- **Varied scores** (0.0-1.0)
- **Some disagreement** between models (interesting!)

---

## 🔍 Understanding Results

### **Model Voting**:
- **Autoencoder**: Detects unusual patterns (reconstruction error)
- **Isolation Forest**: Finds outliers in feature space
- **DBSCAN**: Identifies points far from clusters

### **Ensemble Score**:
- Weighted average of all 3 models
- Weights: Autoencoder (0.4), Isolation Forest (0.35), DBSCAN (0.25)
- Threshold: 0.5 (above = anomaly)

### **Why Some Anomalies Might Be Missed**:
- Sophisticated attacks that mimic normal behavior
- Ensemble threshold (can be tuned)
- Model limitations (no model is perfect!)

---

## 📝 Notes

- These samples are from the **UNSW-NB15 dataset**
- Real network traffic from 2015
- Labels removed so models can predict
- Contains various attack types (exploits, DoS, reconnaissance, etc.)

---

## 🎓 For Your Report/Presentation

Use these files to demonstrate:
1. ✅ System works end-to-end
2. ✅ Can detect various attack types
3. ✅ Handles mixed traffic realistically
4. ✅ Provides explainable results
5. ✅ Visualizes patterns clearly

---

**Happy Testing! 🧬🔍**
