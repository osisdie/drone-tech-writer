#!/usr/bin/env bash
# Run tests and linting
# Usage: ./scripts/test.sh [--lint-only] [--test-only]

set -euo pipefail

cd "$(dirname "$0")/.."

LINT_ONLY=false
TEST_ONLY=false

for arg in "$@"; do
    case $arg in
        --lint-only)
            LINT_ONLY=true
            ;;
        --test-only)
            TEST_ONLY=true
            ;;
    esac
done

if [[ "$TEST_ONLY" != true ]]; then
    echo "🔍 Running ruff linter..."
    ruff check .

    echo "🎨 Checking formatting..."
    ruff format --check .

    echo "✅ Lint passed!"
fi

if [[ "$LINT_ONLY" != true ]]; then
    echo ""
    echo "🧪 Running tests..."
    pytest tests/ -v

    echo "✅ Tests passed!"
fi
