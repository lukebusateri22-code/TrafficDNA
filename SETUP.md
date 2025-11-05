# TrafficDNA Setup Guide

Complete setup instructions for the TrafficDNA anomaly detection system.

## Prerequisites

### System Requirements
- **Python**: 3.8 or higher
- **Node.js**: 16.x or higher
- **npm**: 8.x or higher
- **RAM**: 8GB minimum (16GB recommended)
- **Storage**: 5GB free space for dataset and models

### Check Your Environment

```bash
# Check Python version
python --version  # or python3 --version

# Check Node.js version
node --version

# Check npm version
npm --version
```

## Installation Steps

### 1. Clone or Navigate to Project

```bash
cd "/Users/cn424694/final 505"
```

### 2. Backend Setup

#### Create Virtual Environment

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
# venv\Scripts\activate
```

#### Install Python Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

This will install:
- TensorFlow/Keras for deep learning
- Scikit-learn for ML algorithms
- Flask for API
- Pandas/NumPy for data processing
- And all other dependencies

### 3. Download Dataset

The UNSW-NB15 dataset is required for training.

```bash
# Run the download instructions script
python scripts/download_data.py
```

This will:
- Create necessary directories
- Display download instructions
- Provide dataset information

**Manual Download:**
1. Visit: https://research.unsw.edu.au/projects/unsw-nb15-dataset
2. Or Kaggle: https://www.kaggle.com/datasets/mrwellsdavid/unsw-nb15
3. Download the CSV files
4. Place them in `data/raw/` directory

### 4. Preprocess Data

Once you have the dataset:

```bash
python scripts/preprocess_data.py
```

This will:
- Load raw UNSW-NB15 data
- Split into train/validation/test sets (60/20/20)
- Save processed data to `data/processed/`

Expected output:
```
Train: ~1.5M samples
Validation: ~500K samples
Test: ~500K samples
```

### 5. Train Models

Train the ensemble model:

```bash
python scripts/train_models.py
```

This process will:
1. Load preprocessed data
2. Train Autoencoder (may take 30-60 minutes)
3. Train Isolation Forest (5-10 minutes)
4. Train DBSCAN (5-10 minutes)
5. Evaluate on validation and test sets
6. Save models to `models/` directory

**Note**: Training can take 1-2 hours depending on your hardware. GPU acceleration (if available) will speed this up significantly.

### 6. Frontend Setup

```bash
cd frontend
npm install
```

This installs all React dependencies.

## Running the Application

### Start Backend API

In the project root (with venv activated):

```bash
python src/api/app.py
```

The API will start on `http://localhost:5000`

You should see:
```
Starting TrafficDNA API on 0.0.0.0:5000
API Endpoints:
  GET  /health - Health check
  POST /load_models - Load trained models
  POST /predict - Predict anomalies
  POST /analyze - Detailed analysis with explanations
  ...
```

### Start Frontend

In a new terminal:

```bash
cd frontend
npm start
```

The frontend will start on `http://localhost:3000` and automatically open in your browser.

## Verification

### 1. Check Backend Health

```bash
curl http://localhost:5000/health
```

Expected response:
```json
{
  "status": "healthy",
  "service": "TrafficDNA API",
  "models_loaded": false
}
```

### 2. Load Models via API

```bash
curl -X POST http://localhost:5000/load_models \
  -H "Content-Type: application/json" \
  -d '{"models_dir": "models"}'
```

### 3. Access Frontend

Open browser to `http://localhost:3000`

You should see the TrafficDNA dashboard.

## Quick Start (After Initial Setup)

Once everything is set up, you only need:

```bash
# Terminal 1: Start backend
source venv/bin/activate
python src/api/app.py

# Terminal 2: Start frontend
cd frontend
npm start
```

## Troubleshooting

### Python Dependencies Issues

```bash
# If TensorFlow installation fails, try:
pip install tensorflow-macos  # For Apple Silicon Macs
# or
pip install tensorflow-cpu  # For CPU-only systems

# If other packages fail:
pip install --upgrade pip setuptools wheel
pip install -r requirements.txt
```

### Dataset Not Found

Make sure CSV files are in `data/raw/`:
```bash
ls data/raw/
# Should show: UNSW-NB15_*.csv or similar
```

### Models Not Loading

Check that models exist:
```bash
ls models/
# Should show: autoencoder.h5, isolation_forest.pkl, dbscan.pkl, etc.
```

If missing, retrain:
```bash
python scripts/train_models.py
```

### Port Already in Use

If port 5000 or 3000 is busy:

**Backend**: Edit `config.yaml` and change `api.port`

**Frontend**: Create `frontend/.env`:
```
PORT=3001
```

### Memory Issues During Training

If you run out of memory:
1. Reduce batch size in `config.yaml` (autoencoder.batch_size)
2. Use a smaller subset of data
3. Close other applications

### Frontend Not Connecting to Backend

Check `frontend/package.json` has:
```json
"proxy": "http://localhost:5000"
```

Or set environment variable:
```bash
export REACT_APP_API_URL=http://localhost:5000
```

## Project Structure

```
TrafficDNA/
├── data/
│   ├── raw/              # Downloaded UNSW-NB15 CSV files
│   └── processed/        # Train/val/test splits
├── models/               # Trained model files
├── src/
│   ├── api/             # Flask API
│   ├── models/          # ML model implementations
│   ├── preprocessing/   # Data preprocessing
│   ├── evaluation/      # Metrics and evaluation
│   └── utils/           # Utilities
├── frontend/            # React application
├── scripts/             # Training and setup scripts
├── config.yaml          # Configuration file
└── requirements.txt     # Python dependencies
```

## Next Steps

1. **Explore the Dashboard**: Upload sample network traffic data
2. **Analyze Results**: View anomaly detection and explanations
3. **Tune Models**: Adjust weights in `config.yaml`
4. **Extend Features**: Add new visualizations or models
5. **Deploy**: Consider Docker deployment for production

## Performance Targets

Your trained models should achieve:
- **F1-Score**: > 0.85
- **ROC-AUC**: > 0.90
- **Precision**: > 0.85
- **Recall**: > 0.80
- **Inference Time**: < 100ms per sample

Check `models/evaluation_results.json` for your actual results.

## Support

For issues or questions:
1. Check this setup guide
2. Review error messages carefully
3. Verify all dependencies are installed
4. Ensure dataset is properly downloaded

## Development Mode

For development with auto-reload:

**Backend**:
```bash
export FLASK_ENV=development
python src/api/app.py
```

**Frontend**:
```bash
cd frontend
npm start  # Already has hot reload
```

---

**TrafficDNA** - Because every network has its own behavioral fingerprint 🧬
