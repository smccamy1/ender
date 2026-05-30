#!/bin/bash
# Activate the virtual environment for Organization Simulator
# Usage: source activate.sh

if [ -d "venv" ]; then
    source venv/bin/activate
    echo "✓ Virtual environment activated"
    echo "You can now use the simulator commands:"
    echo "  python -m simulator --help"
else
    echo "❌ Virtual environment not found"
    echo "Run ./quickstart.sh first to set up the project"
fi
