#!/usr/bin/env bash
# Generate a drone tech post
# Usage: ./scripts/generate.sh [options]
# Examples:
#   ./scripts/generate.sh                           # Random category, default language
#   ./scripts/generate.sh --category YOLO           # Specific category
#   ./scripts/generate.sh --lang en --dry-run       # English, preview only
#   ./scripts/generate.sh --topic "YOLOv11 Edge"    # Specific topic

set -euo pipefail

cd "$(dirname "$0")/.."

# Check if .env exists
if [[ ! -f .env ]]; then
    echo "❌ .env file not found. Copy .env.example to .env and configure your API keys."
    exit 1
fi

# Run the generator
drone-writer generate "$@"
