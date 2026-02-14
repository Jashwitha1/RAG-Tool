#!/bin/bash

# RAG Tool Web Frontend Startup Script
# Starts the Flask web server

cd /Users/sud/Downloads/code/RAG-Tool

# Activate virtual environment
source .venv/bin/activate

# Install Flask if needed
pip install -q Flask Flask-CORS 2>/dev/null || true

# Run the web app
echo "🚀 Starting RAG Tool Web Interface..."
echo "📱 Open your browser to: http://localhost:3000"
echo "🛑 Press Ctrl+C to stop the server"
echo ""

python app.py
