#!/usr/bin/env bash

# Run tests for DocRAG
# Usage: ./run_tests.sh

echo "Running DocRAG Test Suite"
echo "================================"
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Virtual environment not found. Running setup..."
    bash setup.sh
fi

# Activate virtual environment
source venv/bin/activate

# Run tests with coverage
echo "[1] Running unit tests..."
pytest tests/ -v --tb=short

echo ""
echo "[2] Running tests with coverage..."
pytest tests/ --cov=src --cov-report=html

echo ""
echo "[3] Test Results Summary"
echo "================================"
pytest tests/ --cov=src --cov-report=term-missing

echo ""
echo "HTML coverage report generated in htmlcov/index.html"
echo "================================"
