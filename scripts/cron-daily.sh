#!/bin/bash
# Daily cron job script for automated post generation
# Usage: Add to crontab: 0 9 * * * /path/to/scripts/cron-daily.sh
#
# Example crontab entry (runs daily at 9 AM):
#   0 9 * * * cd /path/to/ai-drone-tech && ./scripts/cron-daily.sh >> logs/cron.log 2>&1

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

cd "$PROJECT_DIR"

# Create logs directory if it doesn't exist
mkdir -p logs

# Log start time
echo "=========================================="
echo "Cron job started at $(date)"
echo "=========================================="

# Check if .env exists
if [ ! -f .env ]; then
    echo "❌ Error: .env file not found"
    exit 1
fi

# Activate virtual environment if it exists
if [ -d .venv ]; then
    source .venv/bin/activate
fi

# Generate post (random category, default language from .env)
drone-writer generate

echo "=========================================="
echo "Cron job completed at $(date)"
echo "=========================================="
