#!/usr/bin/env python3
"""
Vercel serverless function for Sayari Supply Chain Analysis
"""

import os
import sys
from pathlib import Path

# Add current directory to path
sys.path.insert(0, str(Path(__file__).parent))

# Import the simplified Flask app for Vercel
from app_vercel import app

# Export the app for Vercel
app = app