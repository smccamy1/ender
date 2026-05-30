#!/bin/bash

# Quick start script for Organization Simulator

set -e

echo "================================================"
echo "Organization Simulator - Quick Start"
echo "================================================"
echo

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed"
    echo "Please install Python 3.9 or higher"
    exit 1
fi

echo "✓ Python detected: $(python3 --version)"

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "⚠️  Docker is not installed"
    echo "Please install Docker from https://www.docker.com/get-started"
    echo
fi

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo
    echo "Creating virtual environment..."
    python3 -m venv venv
    echo "✓ Virtual environment created"
else
    echo
    echo "✓ Virtual environment already exists"
fi

# Activate virtual environment
echo
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo
echo "Installing dependencies..."
pip install -q --upgrade pip
pip install -q -r requirements.txt
echo "✓ Dependencies installed"

# Create .env file if it doesn't exist
if [ ! -f ".env" ]; then
    if [ -f ".env.example" ]; then
        cp .env.example .env
        echo "✓ Created .env file"
        echo "⚠️  Please edit .env and add your API keys"
    fi
fi

# Run setup
echo
python3 setup.py

echo
echo "================================================"
echo "Setup Complete!"
echo "================================================"
echo
echo "⚠️  IMPORTANT: To use the simulator, activate the virtual environment:"
echo "  source venv/bin/activate"
echo
echo "Then try creating your first simulation:"
echo "  python -m simulator create --template saas-startup --name demo-company"
echo
echo "Or run this to activate and stay in the environment:"
echo "  source venv/bin/activate && exec \$SHELL"
echo
echo "For more information:"
echo "  cat GETTING_STARTED.md"
echo

# Keep the virtual environment activated by spawning a new shell
echo "================================================"
echo "Activating virtual environment in new shell..."
echo "================================================"
echo
source venv/bin/activate
exec $SHELL
