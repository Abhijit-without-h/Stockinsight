#!/bin/bash

echo "==================================="
echo "StockInsight - Quick Start"
echo "==================================="
echo

# Check if venv exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate venv
echo "Activating virtual environment..."
source venv/bin/activate

# Check if dependencies are installed
if ! python -c "import streamlit" 2>/dev/null; then
    echo "Installing dependencies..."
    pip install -r requirements.txt
fi

# Check .env file
if [ ! -f ".env" ]; then
    echo "⚠️  Warning: .env file not found!"
    echo "Please create a .env file with your configuration."
    echo
    echo "Example .env content:"
    echo "MYSQL_HOST=localhost"
    echo "MYSQL_USER=root"
    echo "MYSQL_PASSWORD=your_password"
    echo "MYSQL_DB=stockinsight"
    echo "OPENROUTER_API_KEY=your_api_key"
    echo
    read -p "Press Enter to continue or Ctrl+C to exit..."
fi

echo
echo "Starting Streamlit app..."
echo "App will open at: http://localhost:8501"
echo
streamlit run streamlit_app.py
