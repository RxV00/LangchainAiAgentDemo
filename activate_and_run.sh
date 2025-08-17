#!/bin/bash
# Script to activate virtual environment and run commands

echo "🔥 Activating virtual environment and running Phase 1 demo..."

# Check if virtual environment exists
if [ ! -d ".venv" ]; then
    echo "❌ Virtual environment not found! Please run setup first."
    exit 1
fi

# Activate virtual environment
source .venv/bin/activate

echo "✅ Virtual environment activated"
echo "Python: $(which python)"
echo "Packages: $(pip list | grep anthropic)"

# Run the command passed as argument, or default to live demo
if [ $# -eq 0 ]; then
    echo "🚀 Running full agent demo..."
    python run_live_demo.py --full
else
    echo "🚀 Running: $@"
    "$@"
fi