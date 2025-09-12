"""
Vercel serverless function for Sayari Supply Chain Analysis
"""

import os
import sys
from pathlib import Path

# Add current directory to path
sys.path.insert(0, str(Path(__file__).parent))

# Import the simplified Flask app for Vercel
from app_vercel import app as application

# Export the app for Vercel (Vercel expects 'app' variable)
app = application