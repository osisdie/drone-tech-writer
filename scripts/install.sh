#!/bin/bash
# Quick install script (without virtual environment setup)
# Usage: ./scripts/install.sh

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

cd "$PROJECT_DIR"

echo "📥 Installing drone-tech-writer..."

# Install in development mode
pip install -e ".[dev]"

echo "✅ Installation complete!"
echo "Run 'drone-writer --help' to get started."
