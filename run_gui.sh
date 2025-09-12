#!/bin/bash

# Install dependencies if not already installed
echo "Installing dependencies..."
pip install -r requirements.txt

# Run the Flask app
echo "Starting Sayari Supply Chain Analysis GUI..."
echo "Access the application at: http://localhost:5000"
python app.py