#!/usr/bin/env python3
"""
Flask GUI for Sayari Supply Chain Analysis
Interactive web interface for configuring and running supply chain analysis
"""

from flask import Flask, render_template, request, jsonify, send_file, session
from flask_cors import CORS
from dotenv import load_dotenv
import json
import os
import sys
import threading
import queue
import time
from datetime import datetime
import csv
import io
import tempfile
from typing import Dict, List, Optional, Any
from pathlib import Path

# Load environment variables from .env file
load_dotenv()

# Import the Sayari API client from our existing script
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from sayari_supply_chain import Config, SayariAPIClient, SupplyChainAnalyzer

# Request/Response logging system
request_logs = []
MAX_LOGS = 50  # Keep last 50 log entries

def log_request_response(method, url, request_data=None, response_data=None, status_code=None, error=None):
    """Log API request and response for debugging"""
    global request_logs
    
    log_entry = {
        "timestamp": datetime.now().isoformat(),
        "method": method,
        "url": url,
        "request_data": request_data,
        "response_data": response_data,
        "status_code": status_code,
        "error": str(error) if error else None
    }
    
    request_logs.append(log_entry)
    
    # Keep only the last MAX_LOGS entries
    if len(request_logs) > MAX_LOGS:
        request_logs.pop(0)

app = Flask(__name__)
app.secret_key = os.getenv('FLASK_SECRET_KEY', os.urandom(24))
CORS(app)

# Global variables for progress tracking
progress_queue = queue.Queue()
analysis_results = {}
current_analysis_id = None

# Load configuration from JSON file
def load_config():
    """Load configuration from config.json"""
    config_path = Path(__file__).parent / "config.json"
    try:
        with open(config_path, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        # Return minimal defaults if config file not found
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

# Load configuration
APP_CONFIG = load_config()


class EnhancedSupplyChainAnalyzer(SupplyChainAnalyzer):
    """Extended analyzer with progress reporting"""
    
    def __init__(self, client: SayariAPIClient, progress_callback=None):
        super().__init__(client)
        self.progress_callback = progress_callback
        
    def analyze_supplier_with_filters(self, supplier_name: str, filters: Dict) -> List[Dict]:
        """Analyze supplier with custom filters"""
        results = []
        
        # Report progress
        if self.progress_callback:
            self.progress_callback(f"Searching for {supplier_name}...")
        
        # Search for supplier entities with trade search filters
        search_filters = {
            "supplier_name": [supplier_name]
        }
        
        # Add HS codes for trade search
        trade_hs_codes = filters.get("trade_hs_codes", [])
        if trade_hs_codes:
            search_filters["hs_code"] = trade_hs_codes
        else:
            search_filters["hs_code"] = self.client.config.HS_CODES
        
        # Add shipment countries if specified
        shipment_countries = filters.get("trade_shipment_countries", [])
        if shipment_countries:
            search_filters["shipment_country"] = shipment_countries
        
        suppliers = self._search_with_custom_filters(search_filters)
        
        # Track trade search metrics
        trade_search_metrics = {
            "supplier_name": supplier_name,
            "entities_found": len(suppliers),
            "search_filters_applied": search_filters
        }
        
        if not suppliers:
            if self.progress_callback:
                self.progress_callback(f"No entities found for {supplier_name}")
            return [{
                "supplier_name": supplier_name,
                "entity_id": "N/A",
                "entity_label": "N/A",
                "has_supply_chain": False,
                "trade_search_entities_found": 0,
                "trade_search_filters": json.dumps(search_filters),
                "tier2_suppliers": "",
                "tier2_count": 0,
                "tier3_suppliers": "",
                "tier3_count": 0,
                "tier4_suppliers": "",
                "tier4_count": 0,
                "tier5_suppliers": "",
                "tier5_count": 0,
                "components_found": "",
                "filters_applied": json.dumps(filters)
            }]
        
        # Process each entity
        for supplier in suppliers:
            entity_id = supplier.get("id")
            entity_label = supplier.get("label", "Unknown")
            
            if self.progress_callback:
                self.progress_callback(f"Analyzing supply chain for {entity_label}...")
            
            # Get upstream supply chain with filters
            supply_chain = self._get_upstream_with_filters(entity_id, entity_label, filters)
            
            # Process results
            suppliers_by_tier = self.extract_suppliers_by_tier(supply_chain)
            
            components = set()
            if supply_chain and "data" in supply_chain:
                data = supply_chain.get("data", {})
                paths = data.get("paths", [])
                component_codes = filters.get("component_codes", self.client.config.COMPONENT_CODES)
                
                for path_info in paths:
                    path = path_info.get("path", [])
                    for path_element in path:
                        components_data = path_element.get("components", [])
                        for component in components_data:
                            hs_code = component.get("hs_code")
                            if hs_code and hs_code in component_codes:
                                components.add(hs_code)
            
            result = {
                "supplier_name": supplier_name,
                "entity_id": entity_id,
                "entity_label": entity_label,
                "has_supply_chain": bool(supply_chain and "data" in supply_chain),
                "trade_search_entities_found": len(suppliers),
                "trade_search_filters": json.dumps(search_filters),
                "tier2_suppliers": "; ".join(sorted(suppliers_by_tier["tier2"])),
                "tier2_count": len(suppliers_by_tier["tier2"]),
                "tier3_suppliers": "; ".join(sorted(suppliers_by_tier["tier3"])),
                "tier3_count": len(suppliers_by_tier["tier3"]),
                "tier4_suppliers": "; ".join(sorted(suppliers_by_tier["tier4"])),
                "tier4_count": len(suppliers_by_tier["tier4"]),
                "tier5_suppliers": "; ".join(sorted(suppliers_by_tier["tier5"])),
                "tier5_count": len(suppliers_by_tier["tier5"]),
                "components_found": "; ".join(sorted(components)),
                "filters_applied": json.dumps(filters)
            }
            
            results.append(result)
            
            if self.progress_callback:
                self.progress_callback(f"Completed analysis for {entity_label}")
        
        return results
    
    def _search_with_custom_filters(self, search_filters: Dict) -> List[Dict]:
        """Search with custom filters - handles pagination"""
        if not self.client.authenticate():
            return []
        
        all_suppliers = []
        offset = 0  # API uses 0-based offset (first page starts at 0)
        limit = 100  # Max limit is 100
        max_pages = 50  # Safety limit to prevent infinite loops
        page_count = 0
        
        try:
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.client.token}"
            }
            
            url = f"{self.client.config.BASE_URL}{self.client.config.SUPPLIER_SEARCH_ENDPOINT}"
            
            while page_count < max_pages:
                # Use offset pagination in query string (0-based offset)
                search_data = {
                    "filter": search_filters
                }
                
                # Add offset and limit as query parameters
                params = {
                    "offset": offset,
                    "limit": limit
                }
                
                page_count += 1
                
                # Debug logging
                print(f"🔍 Pagination request (Page {page_count}/{max_pages}) - Offset: {offset}, Limit: {limit}, Total collected so far: {len(all_suppliers)}")
                
                response = self.client.session.post(url, json=search_data, headers=headers, params=params)
                
                # Log the request and response with pagination info
                response_for_log = response.json() if response.status_code == 200 else response.text
                if response.status_code == 200 and isinstance(response_for_log, dict):
                    size_info = response_for_log.get("size", {})
                    # Add pagination summary to log for easier debugging
                    response_for_log["_pagination_summary"] = {
                        "items_in_page": len(response_for_log.get("data", [])),
                        "current_offset": offset,
                        "total_items": size_info.get("count", "unknown"),
                        "qualifier": size_info.get("qualifier", "unknown")
                    }
                
                log_request_response(
                    method="POST",
                    url=f"{url}?offset={offset}&limit={limit}",
                    request_data=search_data,
                    response_data=response_for_log,
                    status_code=response.status_code
                )
                
                if response.status_code != 200:
                    print(f"❌ API Error - Status: {response.status_code}, Response: {response.text}")
                    break
                    
                response_data = response.json()
                data = response_data.get("data", [])
                
                # Get total count from size field (preferred) or fallback to count
                size_info = response_data.get("size", {})
                total = size_info.get("count", response_data.get("count", 0))
                qualifier = size_info.get("qualifier", "unknown")
                
                print(f"📊 API Response - Got {len(data)} items, Total available: {total} ({qualifier}), Currently have: {len(all_suppliers)}")
                
                # Calculate estimated pages needed
                if total > 0 and len(all_suppliers) == len(data):  # First page
                    estimated_pages = (total + limit - 1) // limit  # Ceiling division
                    print(f"📋 Estimated pages needed: {estimated_pages} (based on {total} total items)")
                
                if not data:
                    print("🛑 No more data returned, stopping pagination")
                    break
                    
                # Debug: Check for duplicate IDs to detect recycling
                new_ids = [item.get('id') for item in data if 'id' in item]
                existing_ids = [item.get('id') for item in all_suppliers if 'id' in item]
                duplicate_count = len([id for id in new_ids if id in existing_ids])
                
                if duplicate_count > 0:
                    print(f"⚠️  WARNING: Found {duplicate_count}/{len(new_ids)} duplicate IDs - API is recycling results!")
                    print(f"🔍 Sample new IDs: {new_ids[:3]}")
                    print(f"🔍 Sample existing IDs: {existing_ids[:3]}")
                    # If all results are duplicates, we've hit the end
                    if duplicate_count == len(new_ids):
                        print("🛑 All results are duplicates - stopping pagination")
                        break
                
                # Filter out duplicates before extending
                unique_data = [item for item in data if item.get('id') not in existing_ids]
                print(f"📋 Adding {len(unique_data)} unique items (filtered {len(data) - len(unique_data)} duplicates)")
                
                all_suppliers.extend(unique_data)
                
                # Check if we got all results
                if len(all_suppliers) >= total:
                    print(f"✅ Retrieved all {len(all_suppliers)} suppliers")
                    break
                    
                if len(data) < limit:
                    print(f"✅ Last page received (got {len(data)} < limit {limit})")
                    break
                    
                offset = len(all_suppliers)  # Next item position (0-based, so 100 items = offset 100 for next page)
                
                # Progress update
                current_page = (offset // limit) + 1
                if self.progress_callback:
                    self.progress_callback(f"Retrieved {len(all_suppliers)}/{total} supplier entities (page {current_page})...")
                    
                print(f"➡️  Continuing to page {current_page + 1} - New offset: {offset}")
            
            # Check if we hit the safety limit
            if page_count >= max_pages:
                print(f"⚠️  WARNING: Hit maximum page limit ({max_pages}) - there may be more results available")
                    
            if self.progress_callback and all_suppliers:
                self.progress_callback(f"Found {len(all_suppliers)} total supplier entities")
                
            return all_suppliers
            
        except Exception as e:
            log_request_response(
                method="POST", 
                url=f"{self.client.config.BASE_URL}{self.client.config.SUPPLIER_SEARCH_ENDPOINT}",
                request_data=search_filters,
                error=e
            )
            print(f"Search error: {e}")
            return []
    
    def _get_upstream_with_filters(self, entity_id: str, entity_label: str, filters: Dict) -> Dict:
        """Get upstream supply chain with custom filters"""
        if not self.client.authenticate():
            return {}
        
        try:
            # Build params as a list of tuples to support multiple values per key
            param_list = []
            
            # Add date filters
            if filters.get("min_date"):
                param_list.append(("min_date", filters["min_date"]))
            if filters.get("max_date"):
                param_list.append(("max_date", filters["max_date"]))
            
            # Add tier-specific country filters
            tier_countries = filters.get("tier_countries", {})
            for tier, countries in tier_countries.items():
                if countries:
                    tier_param = f"{tier}_shipment_country"
                    for country in countries:
                        param_list.append((tier_param, country))
            
            # Add product filter
            product_filter = filters.get("product_filter", [])
            for product in product_filter:
                param_list.append(("product", product))
            
            # Add general country filter
            country_filter = filters.get("country_filter", [])
            for country in country_filter:
                param_list.append(("country", country))
            
            # Add component codes
            component_codes = filters.get("component_codes", [])
            if component_codes:
                for code in component_codes:
                    param_list.append(("component", code))
            else:
                # Use default component codes if none specified
                for code in self.client.config.COMPONENT_CODES:
                    param_list.append(("component", code))
            
            # Add risk filters
            risk_include = filters.get("risk_include", [])
            for risk in risk_include:
                param_list.append(("risk", risk))
            
            risk_exclude = filters.get("risk_exclude", [])
            for risk in risk_exclude:
                param_list.append(("-risk", risk))
            
            # Add depth and limit
            if filters.get("max_depth"):
                param_list.append(("max_depth", filters["max_depth"]))
            
            if filters.get("limit"):
                param_list.append(("limit", filters["limit"]))
            
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.client.token}"
            }
            
            url = f"{self.client.config.BASE_URL}{self.client.config.UPSTREAM_ENDPOINT}/{entity_id}"
            
            # Use param_list for the request to support multiple values per key
            response = self.client.session.get(url, params=param_list, headers=headers)
            
            # Log the request and response  
            param_str = "&".join([f"{k}={v}" for k, v in param_list]) if param_list else ""
            full_url = f"{url}?{param_str}" if param_str else url
            
            # Convert param_list to dict for logging readability
            params_dict = {}
            for key, value in param_list:
                if key in params_dict:
                    if isinstance(params_dict[key], list):
                        params_dict[key].append(value)
                    else:
                        params_dict[key] = [params_dict[key], value]
                else:
                    params_dict[key] = value
            
            log_request_response(
                method="GET",
                url=full_url,
                request_data={"params": params_dict, "entity_id": entity_id, "entity_label": entity_label},
                response_data=response.json() if response.status_code == 200 else response.text,
                status_code=response.status_code
            )
            
            if response.status_code == 200:
                data = response.json()
                print(f"Successfully retrieved supply chain for {entity_label}")
                
                # Debug: Log the structure of the response
                if "data" in data:
                    paths = data.get("data", {}).get("paths", [])
                    entities = data.get("data", {}).get("entities", {})
                    print(f"Supply chain contains {len(paths)} paths and {len(entities)} entities")
                    
                    # Log tier information for debugging
                    for i, path_info in enumerate(paths[:2]):  # Log first 2 paths only
                        path = path_info.get("path", [])
                        tiers = [p.get("tier") for p in path]
                        entity_ids = [p.get("entity_id") for p in path]
                        print(f"Path {i+1} - Tiers: {tiers}, Entities: {len(entity_ids)}")
                
                return data
            return {}
            
        except Exception as e:
            log_request_response(
                method="GET",
                url=f"{self.client.config.BASE_URL}{self.client.config.UPSTREAM_ENDPOINT}/{entity_id}",
                request_data={"entity_id": entity_id, "entity_label": entity_label, "filters": filters},
                error=e
            )
            print(f"Upstream fetch error: {e}")
            return {}


def run_analysis_thread(analysis_id: str, suppliers: List[str], filters: Dict):
    """Background thread for running analysis"""
    global analysis_results
    
    try:
        # Initialize configuration and client from environment
        config = Config()
        client = SayariAPIClient(config)
        
        # Create analyzer with progress callback
        def progress_callback(message):
            progress_queue.put({
                "analysis_id": analysis_id,
                "message": message,
                "timestamp": datetime.now().isoformat()
            })
        
        analyzer = EnhancedSupplyChainAnalyzer(client, progress_callback)
        
        # Run analysis
        all_results = []
        trade_search_counts = {}  # Track unique trade search counts per supplier
        total = len(suppliers)
        
        for i, supplier in enumerate(suppliers, 1):
            progress_queue.put({
                "analysis_id": analysis_id,
                "progress": int((i - 1) / total * 100),
                "message": f"Processing {supplier} ({i}/{total})",
                "timestamp": datetime.now().isoformat()
            })
            
            results = analyzer.analyze_supplier_with_filters(supplier, filters)
            
            # Store the trade search count once per supplier (not per entity)
            if results:
                # Get trade search count from the first result (all results for same supplier have same count)
                trade_search_counts[supplier] = results[0].get("trade_search_entities_found", 0)
            else:
                trade_search_counts[supplier] = 0
                
            all_results.extend(results)
            
            # Small delay between requests
            if i < total:
                time.sleep(1)
        
        # Store results with separate trade search counts
        analysis_results[analysis_id] = {
            "status": "completed",
            "results": all_results,
            "trade_search_counts": trade_search_counts,  # Store separately
            "timestamp": datetime.now().isoformat()
        }
        
        progress_queue.put({
            "analysis_id": analysis_id,
            "progress": 100,
            "status": "completed",
            "message": f"Analysis complete! Processed {len(all_results)} entities.",
            "timestamp": datetime.now().isoformat()
        })
        
    except Exception as e:
        analysis_results[analysis_id] = {
            "status": "error",
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }
        
        progress_queue.put({
            "analysis_id": analysis_id,
            "status": "error",
            "message": f"Error: {str(e)}",
            "timestamp": datetime.now().isoformat()
        })


@app.route('/')
def index():
    """Main page"""
    return render_template('index.html', config=APP_CONFIG)


@app.route('/api/start_analysis', methods=['POST'])
def start_analysis():
    """Start supply chain analysis"""
    global current_analysis_id
    
    data = request.json
    
    # Generate analysis ID
    analysis_id = f"analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    current_analysis_id = analysis_id
    
    # Extract segmented filters
    trade_filters = data.get("trade_search_filters", {})
    supply_chain_filters = data.get("supply_chain_filters", {})
    
    filters = {
        # Trade search filters
        "trade_hs_codes": trade_filters.get("hs_codes", []),
        "trade_shipment_countries": trade_filters.get("shipment_countries", []),
        
        # Supply chain filters  
        "component_codes": supply_chain_filters.get("component_codes", []),
        "product_filter": supply_chain_filters.get("product_filter", []),
        "country_filter": supply_chain_filters.get("country_filter", []),
        "tier_countries": supply_chain_filters.get("tier_countries", {}),
        "risk_include": supply_chain_filters.get("risk_include", []),
        "risk_exclude": supply_chain_filters.get("risk_exclude", []),
        "max_depth": supply_chain_filters.get("max_depth", 4),
        "limit": supply_chain_filters.get("limit"),
        
        # Date filters (apply to both)
        "min_date": data.get("min_date"),
        "max_date": data.get("max_date")
    }
    
    # Get suppliers
    suppliers = data.get("suppliers", [])
    
    # Initialize results
    analysis_results[analysis_id] = {
        "status": "running",
        "timestamp": datetime.now().isoformat()
    }
    
    # Start background thread
    thread = threading.Thread(
        target=run_analysis_thread,
        args=(analysis_id, suppliers, filters)
    )
    thread.daemon = True
    thread.start()
    
    return jsonify({
        "analysis_id": analysis_id,
        "status": "started",
        "suppliers": suppliers,
        "filters": filters
    })


@app.route('/api/progress/<analysis_id>')
def get_progress(analysis_id):
    """Get analysis progress"""
    messages = []
    
    # Get all messages from queue
    while not progress_queue.empty():
        try:
            msg = progress_queue.get_nowait()
            if msg.get("analysis_id") == analysis_id:
                messages.append(msg)
        except queue.Empty:
            break
    
    # Get current status
    status = analysis_results.get(analysis_id, {}).get("status", "unknown")
    
    return jsonify({
        "analysis_id": analysis_id,
        "status": status,
        "messages": messages
    })


@app.route('/api/results/<analysis_id>')
def get_results(analysis_id):
    """Get analysis results"""
    if analysis_id not in analysis_results:
        return jsonify({"error": "Analysis not found"}), 404
    
    result = analysis_results[analysis_id]
    
    if result["status"] == "completed":
        # Get trade search counts from the separate storage
        trade_search_counts = result.get("trade_search_counts", {})
        
        return jsonify({
            "status": "completed",
            "results": result["results"],
            "summary": {
                "total_entities": len(result["results"]),
                "with_supply_chain": sum(1 for r in result["results"] if r["has_supply_chain"]),
                "total_tier2": sum(r["tier2_count"] for r in result["results"]),
                "total_tier3": sum(r["tier3_count"] for r in result["results"]),
                "total_tier4": sum(r["tier4_count"] for r in result["results"]),
                "total_tier5": sum(r["tier5_count"] for r in result["results"]),
                "trade_search_summary": {
                    "total_entities_found": sum(trade_search_counts.values()),
                    "unique_suppliers_searched": len(trade_search_counts),
                    "avg_entities_per_supplier": round(
                        sum(trade_search_counts.values()) / len(trade_search_counts), 1
                    ) if len(trade_search_counts) > 0 else 0,
                    "suppliers_breakdown": trade_search_counts
                }
            }
        })
    else:
        return jsonify(result)


@app.route('/api/download/<analysis_id>')
def download_results(analysis_id):
    """Download results in various formats"""
    if analysis_id not in analysis_results:
        return jsonify({"error": "Analysis not found"}), 404
    
    result = analysis_results[analysis_id]
    
    if result["status"] != "completed":
        return jsonify({"error": "Analysis not completed"}), 400
    
    # Get format from query parameter
    format_type = request.args.get('format', 'csv').lower()
    
    # Add map_url to results if not present
    enhanced_results = []
    for row in result["results"]:
        enhanced_row = row.copy()
        if "map_url" not in enhanced_row:
            entity_id = row.get("entity_id", "")
            if entity_id and entity_id != "N/A":
                enhanced_row["map_url"] = f"https://map.sayari.com/resource/entity/{entity_id}"
            else:
                enhanced_row["map_url"] = "N/A"
        enhanced_results.append(enhanced_row)
    
    if format_type == 'json':
        # Return JSON format
        response_data = {
            "analysis_id": analysis_id,
            "timestamp": result["timestamp"],
            "results": enhanced_results,
            "summary": {
                "total_entities": len(enhanced_results),
                "with_supply_chain": sum(1 for r in enhanced_results if r["has_supply_chain"]),
                "total_tier2": sum(r["tier2_count"] for r in enhanced_results),
                "total_tier3": sum(r["tier3_count"] for r in enhanced_results),
                "total_tier4": sum(r["tier4_count"] for r in enhanced_results),
                "total_tier5": sum(r["tier5_count"] for r in enhanced_results),
            }
        }
        
        response = app.response_class(
            json.dumps(response_data, indent=2),
            mimetype='application/json',
            headers={
                "Content-Disposition": f"attachment;filename=sayari_analysis_{analysis_id}.json"
            }
        )
        return response
    
    elif format_type == 'excel':
        # Create Excel file in memory
        try:
            import openpyxl
            from openpyxl import Workbook
            
            wb = Workbook()
            ws = wb.active
            ws.title = "Supply Chain Analysis"
            
            # Add headers
            fieldnames = [
                "supplier_name", "entity_id", "map_url", "entity_label", "has_supply_chain",
                "trade_search_entities_found", "trade_search_filters",
                "tier2_count", "tier2_suppliers", "tier3_count", "tier3_suppliers",
                "tier4_count", "tier4_suppliers", "tier5_count", "tier5_suppliers",
                "components_found", "filters_applied"
            ]
            
            # Add header row
            for col_num, header in enumerate(fieldnames, 1):
                ws.cell(row=1, column=col_num, value=header)
            
            # Add data rows
            for row_num, row_data in enumerate(enhanced_results, 2):
                for col_num, field in enumerate(fieldnames, 1):
                    value = row_data.get(field, "")
                    ws.cell(row=row_num, column=col_num, value=value)
            
            # Save to memory
            excel_output = io.BytesIO()
            wb.save(excel_output)
            excel_output.seek(0)
            
            response = app.response_class(
                excel_output.getvalue(),
                mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
                headers={
                    "Content-Disposition": f"attachment;filename=sayari_analysis_{analysis_id}.xlsx"
                }
            )
            return response
            
        except ImportError:
            # If openpyxl is not available, fall back to CSV
            format_type = 'csv'
    
    # Default to CSV format
    output = io.StringIO()
    
    fieldnames = [
        "supplier_name", "entity_id", "map_url", "entity_label", "has_supply_chain",
        "trade_search_entities_found", "trade_search_filters",
        "tier2_count", "tier2_suppliers", "tier3_count", "tier3_suppliers",
        "tier4_count", "tier4_suppliers", "tier5_count", "tier5_suppliers",
        "components_found", "filters_applied"
    ]
    
    writer = csv.DictWriter(output, fieldnames=fieldnames, extrasaction='ignore')
    writer.writeheader()
    writer.writerows(enhanced_results)
    
    # Create response
    output.seek(0)
    response = app.response_class(
        output.getvalue(),
        mimetype='text/csv',
        headers={
            "Content-Disposition": f"attachment;filename=sayari_analysis_{analysis_id}.csv"
        }
    )
    
    return response


@app.route('/api/test_connection', methods=['POST'])
def test_connection():
    """Test API connection with environment credentials"""
    try:
        config = Config()
        client = SayariAPIClient(config)
        
        if client.authenticate():
            return jsonify({"status": "success", "message": "Connection successful!"})
        else:
            return jsonify({"status": "error", "message": "Authentication failed. Check environment credentials."}), 401
    except ValueError as e:
        return jsonify({"status": "error", "message": str(e)}), 400


@app.route('/api/logs', methods=['GET'])
def get_logs():
    """Get request/response logs"""
    return jsonify({"logs": request_logs})


@app.route('/api/logs', methods=['DELETE'])
def clear_logs():
    """Clear request/response logs"""
    global request_logs
    request_logs = []
    return jsonify({"message": "Logs cleared successfully"})


if __name__ == '__main__':
    debug_mode = os.getenv('FLASK_DEBUG', 'True').lower() == 'true'
    port = int(os.getenv('FLASK_PORT', 5001))
    app.run(debug=debug_mode, host='0.0.0.0', port=port)