# ⚡ TrafficDNA Quick Reference

**One-page cheat sheet for everything you need**

---

## 🚀 Start/Stop

```bash
# Start everything
./start_trafficdna.sh

# Stop everything
./stop_trafficdna.sh

# Clean project
./cleanup.sh
```

---

## 🔗 URLs

- **Dashboard**: http://localhost:3000
- **API**: http://localhost:5555
- **Health**: http://localhost:5555/health

---

## 📁 Key Files

| File | Purpose |
|------|---------|
| `README.md` | Main documentation |
| `QUICKSTART.md` | 5-minute setup |
| `NEW_FEATURES.md` | Latest features |
| `TESTING_GUIDE.md` | How to test |
| `FINAL_SUMMARY.md` | Complete summary |

---

## 🎯 Test Files

- `sample_detected_mixed.csv` - 50 samples (30 anomalies + 20 normal)
- `sample_detected_anomalies.csv` - 30 anomalies only

---

## 🔧 Commands

```bash
# API
python scripts/start_api.py --host 127.0.0.1 --port 5555

# Frontend
cd frontend && npm start

# Test API
python scripts/test_api.py

# Demo
python scripts/demo.py
```

---

## 🎨 Features

| Feature | Status | Location |
|---------|--------|----------|
| Anomaly Detection | ✅ | Dashboard |
| Attack Classification | ✅ NEW | Table |
| 2D Visualization | ✅ | Dashboard |
| 3D Visualization | ✅ NEW | Toggle button |
| Confidence Meters | ✅ NEW | Detail modal |
| PDF Export | ✅ NEW | Top right button |

---

## 🎯 Attack Types

| Icon | Type | Description |
|------|------|-------------|
| ⚡ | DoS | Denial of Service |
| 🎯 | Exploits | Vulnerability exploitation |
| 🔍 | Reconnaissance | Scanning/probing |
| 🎲 | Fuzzers | Random testing |
| ⚠️ | Generic | General suspicious |
| 🚪 | Backdoor | Unauthorized access |
| 📊 | Analysis | Info gathering |
| ✅ | Normal | Normal traffic |

---

## 📊 Expected Results

**From `sample_detected_mixed.csv`:**
- Total: 50 samples
- Anomalies: ~29 (58%)
- Normal: ~21 (42%)
- Attack Types: Fuzzers (40-60%), DoS (10-20%)
- Confidence: 60-80%

---

## 🐛 Troubleshooting

| Problem | Solution |
|---------|----------|
| API not responding | `pkill -f start_api.py && python scripts/start_api.py` |
| Frontend not loading | `cd frontend && npm start` |
| Models not loaded | Click "Load Models" button |
| 3D plot not showing | Hard refresh (Ctrl+Shift+R) |
| PDF not downloading | Check browser downloads settings |

---

## 📦 Project Size

- **Total**: 4.3 GB
- **Core Code**: ~50 MB
- **Models**: 80 MB
- **Data**: 756 MB
- **Dependencies**: 2.8 GB (venv + node_modules)

---

## ✅ Pre-Demo Checklist

- [ ] API running (port 5555)
- [ ] Frontend running (port 3000)
- [ ] Models loaded
- [ ] Sample file ready
- [ ] Browser open
- [ ] No console errors

---

## 🎬 Demo Flow (5 min)

1. **Upload** - `sample_detected_mixed.csv`
2. **Analyze** - Click "Analyze Traffic"
3. **Results** - Show statistics
4. **Attack Types** - Point out badges
5. **3D View** - Toggle and rotate
6. **Details** - Click "View Details"
7. **Export** - Download PDF

---

## 📞 Emergency Commands

```bash
# Kill everything
pkill -f start_api.py
pkill -f "react-scripts start"

# Restart from scratch
./stop_trafficdna.sh
./cleanup.sh
./start_trafficdna.sh

# Check logs
tail -f logs/api.log
```

---

## 🎯 Key Metrics

- **Analysis Time**: 5-10 seconds
- **API Response**: <1 second
- **PDF Generation**: <2 seconds
- **3D Load Time**: <3 seconds
- **Accuracy**: High (60-80% confidence)

---

## 📚 Documentation Map

```
README.md              → Start here
QUICKSTART.md          → Fast setup
NEW_FEATURES.md        → What's new
TESTING_GUIDE.md       → How to test
DEPLOYMENT_CHECKLIST.md → Pre-demo
PROJECT_STRUCTURE.md   → File organization
FINAL_SUMMARY.md       → Complete overview
QUICK_REFERENCE.md     → This file
```

---

## 🎨 UI Elements

| Element | What It Does |
|---------|--------------|
| Upload button | Select CSV file |
| Analyze button | Start analysis |
| 2D/3D toggle | Switch visualization |
| Export PDF | Download report |
| View Details | Show anomaly info |
| Confidence bars | Show confidence levels |
| Attack badges | Show attack types |

---

## 🔑 Important Paths

```
Source:      /src/
Frontend:    /frontend/src/
Scripts:     /scripts/
Config:      /config/config.yaml
Models:      /models/
Sample Data: /sample_detected_*.csv
Docs:        /*.md
```

---

## ⚡ Quick Test

```bash
# 1-minute test
curl http://localhost:5555/health
open http://localhost:3000
# Upload sample_detected_mixed.csv
# Click "Analyze Traffic"
# Done!
```

---

## 🎊 Success Indicators

- ✅ No errors in console
- ✅ Statistics show correctly
- ✅ Attack types display
- ✅ 3D plot rotates
- ✅ PDF downloads
- ✅ Confidence meters animate

---

## 📝 Quick Notes

- **Browser**: Chrome or Firefox recommended
- **Python**: 3.13+
- **Node**: 18+
- **RAM**: 4 GB minimum
- **Disk**: 5 GB space

---

## 🚀 One-Liner Demo

```bash
./start_trafficdna.sh && sleep 10 && open http://localhost:3000
```

---

**Keep this handy during demo! 📋**
