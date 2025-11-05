# TrafficDNA Quick Start Guide

Get TrafficDNA up and running in 5 steps!

## ⚡ Fast Track (5 Steps)

### Step 1: Install Python Dependencies (2 minutes)

```bash
cd "/Users/cn424694/final 505"

# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Step 2: Download Dataset (Manual - 10 minutes)

```bash
# Create data directories
python scripts/download_data.py
```

**Then manually download UNSW-NB15:**
- Visit: https://www.kaggle.com/datasets/mrwellsdavid/unsw-nb15
- Download CSV files
- Place in `data/raw/` folder

### Step 3: Preprocess Data (5 minutes)

```bash
python scripts/preprocess_data.py
```

This creates train/val/test splits in `data/processed/`

### Step 4: Train Models (1-2 hours)

```bash
python scripts/train_models.py
```

**Note**: This takes time! Go grab coffee ☕

The script will:
- Train Autoencoder (30-60 min)
- Train Isolation Forest (5-10 min)
- Train DBSCAN (5-10 min)
- Evaluate performance
- Save models to `models/` directory

### Step 5: Run the Application (2 minutes)

**Option A - Quick Start (Recommended):**
```bash
./start_trafficdna.sh
```

This starts both backend and frontend automatically!

**Option B - Manual Start:**

**Terminal 1 - Backend:**
```bash
source venv/bin/activate
python scripts/start_api.py --host 0.0.0.0 --port 5000
```

**Terminal 2 - Frontend:**
```bash
cd frontend
npm install  # First time only
npm start
```

**Open browser:** http://localhost:3000

**To stop everything:**
```bash
./stop_trafficdna.sh
```

---

## 🎯 What You'll See

1. **TrafficDNA Dashboard** opens in your browser
2. Click **"Load Models"** button
3. **Upload CSV file** with network traffic data
4. Click **"Analyze Traffic"**
5. View **anomaly detection results** with explanations!

---

## 📝 Testing Without Real Data

If you don't have the UNSW-NB15 dataset yet, you can still test the frontend:

1. Create a sample CSV file with these columns:
```csv
dur,spkts,dpkts,sbytes,dbytes,rate,proto,service,state
0.5,10,8,500,400,100,tcp,http,FIN
1.2,50,45,2000,1800,200,tcp,http,CON
```

2. Upload it to test the interface (models won't work without training)

---

## 🔍 Verify Installation

### Check Python Dependencies
```bash
python -c "import tensorflow, sklearn, flask, pandas; print('✓ All imports successful')"
```

### Check Backend
```bash
curl http://localhost:5000/health
# Should return: {"status": "healthy", ...}
```

### Check Frontend
Open http://localhost:3000 - should see TrafficDNA dashboard

---

## 🚨 Common Issues

### Issue: "No module named 'tensorflow'"
**Solution:**
```bash
pip install --upgrade pip
pip install tensorflow
```

### Issue: "Dataset not found"
**Solution:** Make sure CSV files are in `data/raw/` directory

### Issue: "Models not found"
**Solution:** Run training script: `python scripts/train_models.py`

### Issue: "Port 5000 already in use"
**Solution:** 
- Kill existing process: `lsof -ti:5000 | xargs kill -9`
- Or change port in `config.yaml`

### Issue: "npm: command not found"
**Solution:** Install Node.js from https://nodejs.org/

---

## 📊 Expected Results

After training, your models should achieve:
- **F1-Score**: > 0.85
- **ROC-AUC**: > 0.90
- **Precision**: > 0.85
- **Recall**: > 0.80

Check `models/evaluation_results.json` for actual metrics.

---

## 🎓 Project Structure Overview

```
TrafficDNA/
├── src/              # Backend Python code
│   ├── api/          # Flask API
│   ├── models/       # ML models
│   └── preprocessing/# Data pipeline
├── frontend/         # React web app
├── scripts/          # Training scripts
├── data/             # Dataset (you download)
├── models/           # Trained models (generated)
└── config.yaml       # Configuration
```

---

## 💡 Next Steps

1. ✅ Get the system running
2. 📊 Explore the dashboard
3. 🔍 Upload sample traffic data
4. 🎯 Analyze anomaly detection results
5. ⚙️ Tune model parameters in `config.yaml`
6. 📈 Review evaluation metrics
7. 🚀 Deploy to production (Docker)

---

## 📚 Documentation

- **Full Setup**: See `SETUP.md`
- **Project Details**: See `PROJECT_SUMMARY.md`
- **Code Documentation**: Inline comments throughout
- **API Reference**: Check `src/api/app.py`

---

## 🆘 Need Help?

1. Check error messages carefully
2. Review `logs/trafficdna.log`
3. Verify all dependencies installed
4. Ensure dataset is downloaded
5. Confirm models are trained

---

## ⏱️ Time Estimates

| Task | Time |
|------|------|
| Install dependencies | 2 min |
| Download dataset | 10 min |
| Preprocess data | 5 min |
| Train models | 1-2 hours |
| Run application | 2 min |
| **Total** | **~2 hours** |

*Most time is training - it's automated, so you can work on other things!*

---

## 🎉 Success Checklist

- [ ] Virtual environment activated
- [ ] Python dependencies installed
- [ ] UNSW-NB15 dataset downloaded
- [ ] Data preprocessed (train/val/test splits created)
- [ ] Models trained (files in `models/` directory)
- [ ] Backend API running (port 5000)
- [ ] Frontend running (port 3000)
- [ ] Dashboard loads in browser
- [ ] Models loaded successfully
- [ ] Can upload and analyze traffic data

---

**You're ready to detect network anomalies! 🧬**

For detailed information, see `SETUP.md` and `PROJECT_SUMMARY.md`.
