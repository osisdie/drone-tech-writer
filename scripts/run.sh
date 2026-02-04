#!/bin/bash
# Run the drone-writer CLI
# Usage: ./scripts/run.sh [command] [options]
# Examples:
#   ./scripts/run.sh topics
#   ./scripts/run.sh generate --category YOLO
#   ./scripts/run.sh config

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

cd "$PROJECT_DIR"

# Activate virtual environment if it exists
if [ -d .venv ]; then
    source .venv/bin/activate
fi

# Run drone-writer with provided arguments
drone-writer "$@"
