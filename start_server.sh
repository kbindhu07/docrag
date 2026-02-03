#!/usr/bin/env bash

# Start DocRAG API server
# Usage: ./start_server.sh

echo "Starting DocRAG API Server..."
echo "================================"

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Virtual environment not found. Running setup..."
    bash setup.sh
fi

# Activate virtual environment
source venv/bin/activate

# Check environment configuration
if [ ! -f ".env" ]; then
    echo "Warning: .env file not found!"
    echo "Creating from template..."
    cp .env.example .env
    echo "Please edit .env with your API keys!"
fi

echo ""
echo "Starting API server on http://0.0.0.0:8000"
echo "Interactive docs available at http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop the server"
echo "================================"
echo ""

# Start server
python -m uvicorn src.api.main:app --host 0.0.0.0 --port 8000 --reload
