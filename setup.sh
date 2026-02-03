#!/bin/bash
# Setup script for DocRAG

echo "========================================"
echo "DocRAG Setup Script"
echo "========================================"
echo ""

# Check Python version
echo "[1] Checking Python version..."
python_version=$(python --version 2>&1 | awk '{print $2}')
echo "✓ Python $python_version installed"
echo ""

# Create virtual environment
echo "[2] Creating virtual environment..."
if [ -d "venv" ]; then
    echo "✓ Virtual environment already exists"
else
    python -m venv venv
    echo "✓ Virtual environment created"
fi
echo ""

# Activate virtual environment
echo "[3] Activating virtual environment..."
source venv/bin/activate
echo "✓ Virtual environment activated"
echo ""

# Install dependencies
echo "[4] Installing dependencies..."
pip install -r requirements.txt --upgrade
echo "✓ Dependencies installed"
echo ""

# Create .env file if it doesn't exist
echo "[5] Configuring environment..."
if [ -f ".env" ]; then
    echo "✓ .env file already exists"
else
    cp .env.example .env
    echo "✓ .env file created from template"
    echo "   Please edit .env with your API keys!"
fi
echo ""

# Create data directories
echo "[6] Setting up data directories..."
mkdir -p data
mkdir -p logs
echo "✓ Data directories created"
echo ""

# Run tests
echo "[7] Running tests..."
pytest --version > /dev/null 2>&1
if [ $? -eq 0 ]; then
    pytest tests/ -v
    echo "✓ Tests completed"
else
    echo "⚠ pytest not found, skipping tests"
fi
echo ""

echo "========================================"
echo "Setup Complete! 🎉"
echo "========================================"
echo ""
echo "Next steps:"
echo "1. Edit .env with your API keys"
echo "2. Run example: python example_usage.py"
echo "3. Start API: python -m uvicorn src.api.main:app --reload"
echo ""
