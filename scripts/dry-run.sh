#!/bin/bash
# Dry run - preview post without saving
# Usage: ./scripts/dry-run.sh [--category CATEGORY]

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

cd "$PROJECT_DIR"

# Check if .env exists
if [ ! -f .env ]; then
    echo "❌ Error: .env file not found"
    echo "   Copy .env.example to .env and configure your API keys"
    exit 1
fi

# Default to random category if none provided
CATEGORY="${1:-}"

echo "🚁 Running dry-run..."
if [ -n "$CATEGORY" ]; then
    drone-writer generate --dry-run --category "$CATEGORY"
else
    drone-writer generate --dry-run
fi
