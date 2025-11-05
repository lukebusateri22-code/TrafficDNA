#!/bin/bash

# TrafficDNA Stop Script
# This script stops both the Flask API and React frontend

echo "=========================================="
echo "🛑 Stopping TrafficDNA Application"
echo "=========================================="
echo ""

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Check if PID file exists
if [ -f ".trafficdna.pid" ]; then
    echo -e "${YELLOW}Reading process IDs...${NC}"
    
    # Read PIDs
    API_PID=$(sed -n '1p' .trafficdna.pid)
    FRONTEND_PID=$(sed -n '2p' .trafficdna.pid)
    
    # Stop API
    if ps -p $API_PID > /dev/null 2>&1; then
        echo -e "${YELLOW}Stopping Flask API (PID: $API_PID)...${NC}"
        kill $API_PID
        echo -e "${GREEN}✓ API stopped${NC}"
    else
        echo -e "${YELLOW}API process not found${NC}"
    fi
    
    # Stop Frontend
    if ps -p $FRONTEND_PID > /dev/null 2>&1; then
        echo -e "${YELLOW}Stopping React frontend (PID: $FRONTEND_PID)...${NC}"
        kill $FRONTEND_PID
        echo -e "${GREEN}✓ Frontend stopped${NC}"
    else
        echo -e "${YELLOW}Frontend process not found${NC}"
    fi
    
    # Remove PID file
    rm .trafficdna.pid
    echo -e "${GREEN}✓ Cleaned up PID file${NC}"
else
    echo -e "${YELLOW}No PID file found. Trying to stop by port...${NC}"
    
    # Stop process on port 5000 (API)
    API_PID=$(lsof -ti:5000)
    if [ ! -z "$API_PID" ]; then
        echo -e "${YELLOW}Stopping process on port 5000 (PID: $API_PID)...${NC}"
        kill $API_PID
        echo -e "${GREEN}✓ Port 5000 freed${NC}"
    fi
    
    # Stop process on port 3000 (Frontend)
    FRONTEND_PID=$(lsof -ti:3000)
    if [ ! -z "$FRONTEND_PID" ]; then
        echo -e "${YELLOW}Stopping process on port 3000 (PID: $FRONTEND_PID)...${NC}"
        kill $FRONTEND_PID
        echo -e "${GREEN}✓ Port 3000 freed${NC}"
    fi
fi

echo ""
echo "=========================================="
echo -e "${GREEN}✓ TrafficDNA stopped successfully${NC}"
echo "=========================================="
