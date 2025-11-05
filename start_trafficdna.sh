#!/bin/bash

# TrafficDNA Startup Script
# This script starts both the Flask API and React frontend

echo "=========================================="
echo "🚀 Starting TrafficDNA Application"
echo "=========================================="
echo ""

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo -e "${YELLOW}⚠️  Virtual environment not found. Creating...${NC}"
    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
else
    source venv/bin/activate
fi

# Check if models exist
if [ ! -d "models" ] || [ ! -f "models/autoencoder.h5" ]; then
    echo -e "${YELLOW}⚠️  Trained models not found!${NC}"
    echo "Please train models first:"
    echo "  python scripts/train_models.py"
    exit 1
fi

# Check if node_modules exist
if [ ! -d "frontend/node_modules" ]; then
    echo -e "${YELLOW}⚠️  Frontend dependencies not installed. Installing...${NC}"
    cd frontend
    npm install
    cd ..
fi

echo -e "${GREEN}✓ All dependencies ready${NC}"
echo ""

# Start Flask API in background
echo -e "${BLUE}📡 Starting Flask API on port 5000...${NC}"
python scripts/start_api.py --host 0.0.0.0 --port 5000 > logs/api.log 2>&1 &
API_PID=$!
echo -e "${GREEN}✓ Flask API started (PID: $API_PID)${NC}"

# Wait for API to be ready
echo -e "${YELLOW}⏳ Waiting for API to be ready...${NC}"
sleep 3

# Load models
echo -e "${BLUE}📦 Loading trained models...${NC}"
curl -X POST http://localhost:5000/load_models \
  -H "Content-Type: application/json" \
  -d '{"models_dir": "models"}' \
  -s > /dev/null 2>&1

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓ Models loaded successfully${NC}"
else
    echo -e "${YELLOW}⚠️  Could not auto-load models. You can load them via the UI.${NC}"
fi

echo ""

# Start React frontend in background
echo -e "${BLUE}🌐 Starting React frontend on port 3000...${NC}"
cd frontend
BROWSER=none npm start > ../logs/frontend.log 2>&1 &
FRONTEND_PID=$!
cd ..
echo -e "${GREEN}✓ React frontend started (PID: $FRONTEND_PID)${NC}"

echo ""
echo "=========================================="
echo -e "${GREEN}🎉 TrafficDNA is now running!${NC}"
echo "=========================================="
echo ""
echo "📊 Dashboard:  http://localhost:3000"
echo "📡 API:        http://localhost:5000"
echo "📋 API Health: http://localhost:5000/health"
echo ""
echo "Process IDs:"
echo "  - API:      $API_PID"
echo "  - Frontend: $FRONTEND_PID"
echo ""
echo "Logs:"
echo "  - API:      logs/api.log"
echo "  - Frontend: logs/frontend.log"
echo ""
echo "To stop the application:"
echo "  kill $API_PID $FRONTEND_PID"
echo ""
echo "Or run: ./stop_trafficdna.sh"
echo "=========================================="

# Save PIDs to file for easy stopping
echo "$API_PID" > .trafficdna.pid
echo "$FRONTEND_PID" >> .trafficdna.pid
