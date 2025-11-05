"""
Start the Flask API server with trained models
"""

import argparse
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.api.app import create_app
from src.utils.logger import get_logger

logger = get_logger(__name__)


def main():
    parser = argparse.ArgumentParser(description='Start TrafficDNA API server')
    parser.add_argument('--host', type=str, default='0.0.0.0',
                        help='Host to bind to')
    parser.add_argument('--port', type=int, default=5000,
                        help='Port to bind to')
    parser.add_argument('--debug', action='store_true',
                        help='Run in debug mode')
    parser.add_argument('--config', type=str, default='config/config.yaml',
                        help='Path to config file')
    
    args = parser.parse_args()
    
    logger.info("="*60)
    logger.info("Starting TrafficDNA API Server")
    logger.info("="*60)
    logger.info(f"Host: {args.host}")
    logger.info(f"Port: {args.port}")
    logger.info(f"Debug: {args.debug}")
    logger.info(f"Config: {args.config}")
    logger.info("="*60)
    
    # Create Flask app
    app = create_app(args.config)
    
    logger.info("\n🚀 API Server starting...")
    logger.info(f"📡 API will be available at: http://{args.host}:{args.port}")
    logger.info("\n📋 Available endpoints:")
    logger.info("  GET  /health              - Health check")
    logger.info("  POST /load_models         - Load trained models")
    logger.info("  POST /predict             - Predict anomalies")
    logger.info("  POST /analyze             - Detailed analysis with explanations")
    logger.info("  GET  /model_info          - Get model information")
    logger.info("  POST /batch_predict       - Batch prediction")
    logger.info("\n💡 Next steps:")
    logger.info("  1. Load models: POST /load_models")
    logger.info("  2. Make predictions: POST /predict")
    logger.info("\n" + "="*60)
    
    # Run the app
    app.run(
        host=args.host,
        port=args.port,
        debug=args.debug
    )


if __name__ == '__main__':
    main()
