#!/bin/bash

# TrafficDNA Cleanup Script
# Removes temporary files, caches, and unused artifacts

echo "🧹 Cleaning up TrafficDNA project..."
echo ""

# Remove Python cache files
echo "Removing Python cache files..."
find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null
find . -type f -name "*.pyc" -delete 2>/dev/null
find . -type f -name "*.pyo" -delete 2>/dev/null
echo "✓ Python cache cleaned"

# Remove logs (optional - comment out if you want to keep logs)
# echo "Removing old logs..."
# rm -rf logs/*.log
# echo "✓ Logs cleaned"

# Remove temporary files
echo "Removing temporary files..."
find . -type f -name ".DS_Store" -delete 2>/dev/null
find . -type f -name "*.tmp" -delete 2>/dev/null
find . -type f -name "*~" -delete 2>/dev/null
echo "✓ Temporary files cleaned"

# Remove PID files
echo "Removing PID files..."
rm -f .trafficdna.pid 2>/dev/null
echo "✓ PID files cleaned"

# Remove node_modules cache (optional)
# echo "Cleaning frontend cache..."
# cd frontend && rm -rf .next build dist 2>/dev/null
# cd ..
# echo "✓ Frontend cache cleaned"

echo ""
echo "✅ Cleanup complete!"
echo ""
echo "Project is now clean and ready for deployment or archiving."
