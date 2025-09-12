#!/usr/bin/env python3
"""
Simplified Flask app for Vercel deployment
Note: Server-sent events are not supported in Vercel serverless functions
"""

from flask import Flask, render_template, request, jsonify, send_file
from flask_cors import CORS
from dotenv import load_dotenv
import json
import os
import sys
from datetime import datetime
import csv
import io
import tempfile
from typing import Dict, List, Optional, Any
from pathlib import Path

# Load environment variables
load_dotenv()

# Import the Sayari API client
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from sayari_supply_chain import Config, SayariAPIClient, SupplyChainAnalyzer

app = Flask(__name__, template_folder='templates')
# Use a static fallback for serverless environment
app.secret_key = os.getenv('FLASK_SECRET_KEY', 'dev-secret-key-change-in-production')
CORS(app)

# Load configuration
def load_config():
    """Load configuration from config.json"""
    config_path = Path(__file__).parent / "config.json"
    try:
        with open(config_path, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        return {
            "presets": {
                "suppliers": {},
                "hs_codes": {},
                "components": {},
                "countries": [],
                "risk_factors": []
            },
            "defaults": {
                "min_date": "2023-01-01",
                "max_depth": 4,
                "tier2_country": "CHN"
            }
        }

APP_CONFIG = load_config()

@app.route('/')
def index():
    """Serve the main page"""
    return render_template('index_vercel.html')

@app.route('/api/config')
def get_config():
    """Get application configuration"""
    return jsonify(APP_CONFIG)

@app.route('/api/test-connection', methods=['POST'])
def test_connection():
    """Test Sayari API connection"""
    try:
        data = request.json
        client_id = data.get('client_id') or os.getenv('SAYARI_CLIENT_ID')
        client_secret = data.get('client_secret') or os.getenv('SAYARI_CLIENT_SECRET')
        
        if not client_id or not client_secret:
            return jsonify({
                'success': False,
                'error': 'API credentials not provided'
            }), 400
        
        config = Config()
        config.CLIENT_ID = client_id
        config.CLIENT_SECRET = client_secret
        
        client = SayariAPIClient(config)
        success = client.authenticate()
        
        if success:
            return jsonify({
                'success': True,
                'message': 'Successfully connected to Sayari API'
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Failed to authenticate with Sayari API'
            }), 401
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/analyze', methods=['POST'])
def analyze():
    """Run supply chain analysis (simplified for Vercel)"""
    try:
        data = request.json
        
        # Get credentials
        client_id = data.get('credentials', {}).get('client_id') or os.getenv('SAYARI_CLIENT_ID')
        client_secret = data.get('credentials', {}).get('client_secret') or os.getenv('SAYARI_CLIENT_SECRET')
        
        if not client_id or not client_secret:
            return jsonify({
                'success': False,
                'error': 'API credentials not provided'
            }), 400
        
        # Get suppliers
        suppliers = data.get('suppliers', [])
        if not suppliers:
            return jsonify({
                'success': False,
                'error': 'No suppliers specified'
            }), 400
        
        # Setup client
        config = Config()
        config.CLIENT_ID = client_id
        config.CLIENT_SECRET = client_secret
        
        # Apply filters
        filters = data.get('filters', {})
        if 'trade_hs_codes' in filters:
            config.HS_CODES = filters['trade_hs_codes']
        if 'component_codes' in filters:
            config.COMPONENT_CODES = filters['component_codes']
        
        client = SayariAPIClient(config)
        analyzer = SupplyChainAnalyzer(client)
        
        # Process suppliers
        all_results = []
        for supplier in suppliers[:5]:  # Limit to 5 suppliers for Vercel timeout
            try:
                results = analyzer.analyze_supplier(supplier)
                all_results.extend(results)
            except Exception as e:
                all_results.append({
                    'supplier_name': supplier,
                    'entity_id': 'ERROR',
                    'entity_label': f'Error: {str(e)}',
                    'has_supply_chain': False,
                    'tier2_count': 0,
                    'tier3_count': 0,
                    'tier4_count': 0,
                    'tier5_count': 0,
                    'components_found': ''
                })
        
        return jsonify({
            'success': True,
            'results': all_results,
            'total': len(all_results)
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/export', methods=['POST'])
def export_csv():
    """Export results to CSV"""
    try:
        data = request.json
        results = data.get('results', [])
        
        if not results:
            return jsonify({
                'success': False,
                'error': 'No results to export'
            }), 400
        
        # Create CSV in memory
        output = io.StringIO()
        
        # Define fieldnames
        fieldnames = [
            'supplier_name', 'entity_id', 'entity_label', 'has_supply_chain',
            'tier2_count', 'tier2_suppliers',
            'tier3_count', 'tier3_suppliers',
            'tier4_count', 'tier4_suppliers',
            'tier5_count', 'tier5_suppliers',
            'components_found'
        ]
        
        writer = csv.DictWriter(output, fieldnames=fieldnames)
        writer.writeheader()
        
        for result in results:
            row = {key: result.get(key, '') for key in fieldnames}
            writer.writerow(row)
        
        # Create response
        output.seek(0)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        return send_file(
            io.BytesIO(output.getvalue().encode()),
            mimetype='text/csv',
            as_attachment=True,
            download_name=f'sayari_analysis_{timestamp}.csv'
        )
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/health')
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat()
    })

@app.route('/test')
def test():
    """Simple test endpoint"""
    return jsonify({
        'message': 'Vercel deployment is working!',
        'version': '1.0.2',
        'status': 'Fixed logging issue',
        'timestamp': datetime.now().isoformat()
    })

# Don't run the development server in production
if __name__ == '__main__':
    port = int(os.getenv('FLASK_PORT', 5001))
    app.run(debug=False, port=port)