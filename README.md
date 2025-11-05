# TrafficDNA: Behavioral Network Profiling System

**Anomaly Detection in Network Traffic Using Deep Learning and Behavioral Analysis**

## Overview

TrafficDNA is a web-based anomaly detection system that learns behavioral patterns in network traffic and identifies suspicious activity. Unlike traditional signature-based intrusion detection systems, TrafficDNA uses ensemble machine learning to detect novel threats by recognizing deviations from normal network behavior.

## Key Features

- **Ensemble Anomaly Detection**: Combines Autoencoder, Isolation Forest, and DBSCAN for robust detection
- **Explainable AI**: Provides feature-level explanations for why traffic was flagged as suspicious
- **Interactive Dashboard**: Real-time visualization of network traffic patterns with PCA dimensionality reduction
- **Modern Web Interface**: Built with React and Flask for easy deployment and use
- **High Performance**: Targets <100ms inference time per connection record

## Architecture

```
Frontend (React + TailwindCSS + Recharts)
    ↓
Backend API (Flask)
    ↓
ML Pipeline
    ├─→ Preprocessing (Feature Engineering, Normalization, PCA)
    ├─→ Autoencoder (Reconstruction Error)
    ├─→ Isolation Forest (Anomaly Score)
    └─→ DBSCAN (Cluster Outliers)
    ↓
Ensemble Voting + Feature Importance
    ↓
Results with Explanations
```

## Dataset

This project uses the **UNSW-NB15** dataset from the Australian Centre for Cyber Security:
- 2.5 million network connection records
- 49 features per connection
- Modern attack types: exploits, worms, shellcode, backdoors, DoS, reconnaissance, etc.

## Installation

### Prerequisites
- Python 3.8+
- Node.js 16+
- pip and npm

### Backend Setup

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Download and prepare dataset (instructions in data/README.md)
python scripts/download_data.py
python scripts/preprocess_data.py
```

### Frontend Setup

```bash
cd frontend
npm install
```

## Usage

### Quick Start (All-in-One)

```bash
# Start both API and Frontend
./start_trafficdna.sh

# Stop everything
./stop_trafficdna.sh
```

### Training Models

```bash
# Activate virtual environment
source venv/bin/activate

# Train all models (Autoencoder, Isolation Forest, DBSCAN)
python scripts/train_models.py --data-dir data --models-dir models

# Evaluate trained models
python scripts/evaluate_models.py --models-dir models
```

### Running the Application (Manual)

**Option 1: Start API**
```bash
source venv/bin/activate
python scripts/start_api.py --host 0.0.0.0 --port 5000
```

**Option 2: Start Frontend**
```bash
cd frontend
npm start
```

**Option 3: Test API**
```bash
source venv/bin/activate
python scripts/test_api.py
```

Navigate to `http://localhost:3000` to access the dashboard.
API is available at `http://localhost:5000`.

## Project Structure

```
TrafficDNA/
├── data/                      # Dataset and processed data
│   ├── raw/                   # Original UNSW-NB15 files
│   ├── processed/             # Cleaned and split data
│   └── README.md              # Dataset documentation
├── src/
│   ├── preprocessing/         # Data cleaning and feature engineering
│   ├── models/                # ML model implementations
│   ├── ensemble/              # Ensemble voting logic
│   ├── explainability/        # Feature importance calculation
│   └── api/                   # Flask API
├── frontend/                  # React application
│   ├── src/
│   │   ├── components/        # React components
│   │   ├── services/          # API integration
│   │   └── utils/             # Helper functions
│   └── public/
├── notebooks/                 # Jupyter notebooks for EDA
├── tests/                     # Unit and integration tests
├── models/                    # Saved model files
├── scripts/                   # Utility scripts
├── docs/                      # Additional documentation
├── requirements.txt           # Python dependencies
└── README.md                  # This file
```

## Performance Targets

- **F1-Score**: > 0.85
- **ROC-AUC**: > 0.90
- **Precision**: > 0.85
- **Recall**: > 0.80
- **Inference Time**: < 100ms per record

## Development Timeline

- **Week 1**: Data preparation, EDA, baseline Isolation Forest
- **Week 2**: Autoencoder implementation, DBSCAN, ensemble voting
- **Week 3**: Flask API, explainability features
- **Week 4**: React frontend, testing, deployment

## Technologies

**Backend**:
- Python 3.8+
- TensorFlow/Keras (Deep Learning)
- Scikit-learn (ML algorithms)
- Flask (API)
- Pandas/NumPy (Data processing)

**Frontend**:
- React.js
- TailwindCSS
- Recharts/D3.js
- Axios

**Infrastructure** (Optional):
- Docker
- Redis (Caching)
- PostgreSQL (Storage)

## Contributing

This is a solo academic project for Data Mining and Cybersecurity course. After initial submission, contributions and suggestions are welcome!

## References

1. Liu, F. T., Ting, K. M., & Zhou, Z. H. (2008). Isolation forest. *IEEE ICDM*.
2. Moustafa, N., & Slay, J. (2015). UNSW-NB15: A comprehensive data set for network intrusion detection systems. *MilCIS*.
3. Sakurada, M., & Yairi, T. (2014). Anomaly detection using autoencoders with nonlinear dimensionality reduction. *MLSDA*.
4. Vinayakumar, R., et al. (2019). Deep learning approach for intelligent intrusion detection system. *IEEE Access*.

## License

MIT License - See LICENSE file for details

## Author

Course: Data Mining and Cybersecurity  
Date: November 3, 2025  
Project Type: Web-Hosted Anomaly Detection Application

---

**TrafficDNA** - Because every network has its own behavioral fingerprint.
