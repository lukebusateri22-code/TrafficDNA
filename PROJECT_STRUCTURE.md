# 📁 TrafficDNA Project Structure

**Complete file organization and size breakdown**

---

## 📊 Project Size Overview

```
Total Project Size: 4.3 GB

Breakdown:
├── data/                1.5 GB  (Dataset files)
├── frontend/node_modules/  1.5 GB  (Frontend dependencies)
├── venv/                1.3 GB  (Python virtual environment)
├── models/              80 MB   (Trained ML models)
└── source code/         ~50 MB  (Application code)
```

---

## 🗂️ Directory Structure

```
TrafficDNA/
│
├── 📂 src/                          # Backend source code
│   ├── api/                         # Flask API
│   │   ├── __init__.py
│   │   └── app.py                   # Main API application ⭐
│   │
│   ├── models/                      # ML models
│   │   ├── __init__.py
│   │   ├── autoencoder_model.py     # Deep learning model
│   │   ├── isolation_forest_model.py # Tree-based model
│   │   ├── dbscan_model.py          # Clustering model
│   │   ├── ensemble_model.py        # Ensemble voting ⭐
│   │   └── attack_classifier.py     # Attack type classifier ⭐ NEW
│   │
│   ├── preprocessing/               # Data preprocessing
│   │   ├── __init__.py
│   │   ├── data_loader.py           # Data loading utilities
│   │   ├── feature_engineering.py   # Feature transformations
│   │   └── preprocessor.py          # Main preprocessor ⭐
│   │
│   ├── evaluation/                  # Model evaluation
│   │   ├── __init__.py
│   │   └── metrics.py               # Performance metrics
│   │
│   └── utils/                       # Utilities
│       ├── __init__.py
│       ├── config_loader.py         # Configuration management
│       └── logger.py                # Logging utilities
│
├── 📂 frontend/                     # React frontend
│   ├── public/                      # Static assets
│   │   ├── index.html
│   │   └── favicon.ico
│   │
│   ├── src/                         # React source code
│   │   ├── components/              # React components
│   │   │   ├── Dashboard.js         # Main dashboard ⭐
│   │   │   ├── FileUpload.js        # File upload component
│   │   │   ├── TrafficVisualization.js  # 2D visualization
│   │   │   ├── Visualization3D.js   # 3D visualization ⭐ NEW
│   │   │   ├── AnomalyList.js       # Anomaly table ⭐
│   │   │   ├── Statistics.js        # Statistics cards
│   │   │   ├── ConfidenceMeter.js   # Confidence bars ⭐ NEW
│   │   │   └── AttackBadge.js       # Attack badges ⭐ NEW
│   │   │
│   │   ├── services/                # API services
│   │   │   └── api.js               # API client
│   │   │
│   │   ├── utils/                   # Frontend utilities
│   │   │   └── pdfExport.js         # PDF generation ⭐ NEW
│   │   │
│   │   ├── App.js                   # Root component
│   │   ├── App.css                  # Global styles
│   │   └── index.js                 # Entry point
│   │
│   ├── package.json                 # Frontend dependencies
│   ├── tailwind.config.js           # Tailwind CSS config
│   └── node_modules/                # Dependencies (1.5 GB)
│
├── 📂 scripts/                      # Utility scripts
│   ├── download_data.py             # Download dataset
│   ├── preprocess_data.py           # Preprocess dataset
│   ├── train_models.py              # Train ML models
│   ├── evaluate_models.py           # Evaluate models
│   ├── start_api.py                 # Start API server ⭐
│   ├── test_api.py                  # Test API endpoints
│   └── demo.py                      # Demo script
│
├── 📂 config/                       # Configuration files
│   └── config.yaml                  # Main configuration ⭐
│
├── 📂 data/                         # Dataset (756 MB)
│   ├── raw/                         # Raw UNSW-NB15 data
│   │   ├── UNSW_NB15_training-set.csv
│   │   └── UNSW_NB15_testing-set.csv
│   │
│   └── processed/                   # Preprocessed data
│       ├── train.csv
│       ├── val.csv
│       └── test.csv
│
├── 📂 models/                       # Trained models (80 MB)
│   ├── autoencoder.h5               # Autoencoder weights
│   ├── isolation_forest.pkl         # Isolation Forest model
│   ├── dbscan.pkl                   # DBSCAN model
│   ├── label_encoders.pkl           # Categorical encoders
│   ├── scaler.pkl                   # Numerical scaler
│   ├── pca_viz.pkl                  # PCA for visualization ⭐
│   └── feature_info.pkl             # Feature metadata
│
├── 📂 logs/                         # Application logs
│   ├── trafficdna.log               # General logs
│   └── api.log                      # API logs
│
├── 📂 venv/                         # Python virtual environment (1.3 GB)
│   ├── bin/                         # Executables
│   ├── lib/                         # Python packages
│   └── pyvenv.cfg                   # Environment config
│
├── 📄 Documentation Files
│   ├── README.md                    # Main documentation ⭐
│   ├── QUICKSTART.md                # Quick setup guide
│   ├── FINAL_STATUS.md              # Project status
│   ├── SUCCESS_SUMMARY.md           # Success guide
│   ├── NEW_FEATURES.md              # New features doc ⭐ NEW
│   ├── ENHANCEMENT_COMPLETE.md      # Enhancement summary ⭐ NEW
│   ├── TESTING_GUIDE.md             # Testing guide ⭐ NEW
│   ├── PROJECT_STRUCTURE.md         # This file ⭐ NEW
│   ├── SAMPLE_DATA_README.md        # Sample data guide
│   └── WHATS_NEXT.md                # Future improvements
│
├── 📄 Sample Data Files
│   ├── sample_detected_mixed.csv    # Mixed traffic (50 samples) ⭐
│   └── sample_detected_anomalies.csv # Anomalies (30 samples) ⭐
│
├── 📄 Configuration Files
│   ├── requirements.txt             # Python dependencies
│   ├── .gitignore                   # Git ignore rules
│   ├── .env.example                 # Environment variables template
│   └── Dockerfile                   # Docker configuration
│
├── 📄 Scripts
│   ├── start_trafficdna.sh          # Start everything ⭐
│   ├── stop_trafficdna.sh           # Stop everything ⭐
│   └── cleanup.sh                   # Cleanup script ⭐
│
└── 📄 Other Files
    ├── LICENSE                      # MIT License
    └── .DS_Store                    # (Cleaned)
```

---

## 🌟 Key Files (⭐)

### Backend:
1. `src/api/app.py` - Main API with all endpoints
2. `src/models/ensemble_model.py` - Ensemble voting logic
3. `src/models/attack_classifier.py` - Attack classification (NEW)
4. `src/preprocessing/preprocessor.py` - Data preprocessing pipeline

### Frontend:
1. `frontend/src/components/Dashboard.js` - Main UI
2. `frontend/src/components/AnomalyList.js` - Results display
3. `frontend/src/components/Visualization3D.js` - 3D plot (NEW)
4. `frontend/src/utils/pdfExport.js` - PDF generation (NEW)

### Scripts:
1. `scripts/start_api.py` - API server
2. `start_trafficdna.sh` - Quick start
3. `cleanup.sh` - Project cleanup

### Configuration:
1. `config/config.yaml` - All settings
2. `requirements.txt` - Python packages
3. `frontend/package.json` - Node packages

### Documentation:
1. `README.md` - Main guide
2. `NEW_FEATURES.md` - Feature documentation (NEW)
3. `TESTING_GUIDE.md` - Testing instructions (NEW)

---

## 📦 Dependencies

### Backend (Python):
```
tensorflow==2.17.0        # Deep learning
scikit-learn==1.5.2       # ML algorithms
pandas==2.2.3             # Data manipulation
numpy==1.26.4             # Numerical computing
flask==3.1.0              # Web framework
flask-cors==5.0.0         # CORS support
pyyaml==6.0.2             # Configuration
joblib==1.4.2             # Model serialization
```

### Frontend (Node):
```
react==18.3.1             # UI framework
react-plotly.js==2.6.0    # 3D visualization (NEW)
plotly.js==2.35.2         # Plotting library (NEW)
jspdf==2.5.2              # PDF generation (NEW)
jspdf-autotable==3.8.4    # PDF tables (NEW)
recharts==2.13.3          # 2D charts
axios==1.7.7              # HTTP client
tailwindcss==3.4.15       # CSS framework
```

---

## 🗑️ What Can Be Deleted (Optional)

### For Deployment:
```
# Can remove to save space:
data/raw/                 # Keep only processed data
logs/*.log                # Old logs
venv/                     # Recreate on server
frontend/node_modules/    # Reinstall on server
.DS_Store                 # Already cleaned
__pycache__/              # Already cleaned
```

### For Archiving:
```
# Keep everything except:
logs/*.log                # Temporary logs
*.tmp                     # Temporary files
.DS_Store                 # System files
```

---

## 💾 Backup Essentials

### Must Keep:
```
✅ src/                   # All source code
✅ frontend/src/          # Frontend code
✅ scripts/               # Utility scripts
✅ config/                # Configuration
✅ models/                # Trained models (80 MB)
✅ data/processed/        # Processed data
✅ requirements.txt       # Dependencies
✅ package.json           # Frontend deps
✅ Documentation files    # All .md files
✅ Sample data files      # For testing
```

### Can Recreate:
```
⚠️ venv/                  # pip install -r requirements.txt
⚠️ node_modules/          # npm install
⚠️ logs/                  # Generated at runtime
⚠️ data/raw/              # Can re-download
⚠️ __pycache__/           # Generated automatically
```

---

## 📊 File Count

```
Total Files: ~15,000+ (mostly in node_modules and venv)

Source Code Files:
├── Python files (.py):     ~25 files
├── JavaScript files (.js): ~15 files
├── Config files:           ~10 files
├── Documentation (.md):    ~12 files
└── Data files (.csv):      ~5 files
```

---

## 🎯 Important Paths

### For Development:
```
Source Code:     /src/
Frontend:        /frontend/src/
Scripts:         /scripts/
Config:          /config/config.yaml
```

### For Running:
```
API:             scripts/start_api.py
Frontend:        frontend/npm start
Models:          /models/
Sample Data:     /sample_detected_*.csv
```

### For Documentation:
```
Main Guide:      README.md
Quick Start:     QUICKSTART.md
New Features:    NEW_FEATURES.md
Testing:         TESTING_GUIDE.md
```

---

## 🚀 Quick Navigation

### Start Here:
1. `README.md` - Overview and setup
2. `QUICKSTART.md` - Fast setup (5 minutes)
3. `NEW_FEATURES.md` - Latest features

### For Development:
1. `src/api/app.py` - Add API endpoints
2. `frontend/src/components/` - Add UI components
3. `config/config.yaml` - Change settings

### For Testing:
1. `TESTING_GUIDE.md` - Test all features
2. `sample_detected_mixed.csv` - Test data
3. `scripts/test_api.py` - API tests

---

## ✅ Project Health

```
✅ All source code organized
✅ Dependencies documented
✅ Configuration centralized
✅ Documentation complete
✅ Sample data included
✅ Scripts functional
✅ No unnecessary files
✅ Ready for deployment
```

---

## 📝 Notes

- **Total Size**: 4.3 GB (mostly dependencies and data)
- **Core Code**: ~50 MB (very lightweight!)
- **Models**: 80 MB (reasonable size)
- **Documentation**: Complete and up-to-date
- **Status**: Production-ready ✅

---

**Project is clean, organized, and ready! 🎉**
