#!/usr/bin/env python3
"""
Sayari API Supply Chain Analysis Script
Analyzes supply chains for specified suppliers and exports results to CSV
"""

import os
import sys
import json
import time
import csv
import argparse
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Set

# Load environment variables from .env file
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    # dotenv not available, continue without it
    pass
import requests
from requests.adapters import HTTPAdapter
from requests.packages.urllib3.util.retry import Retry

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(f'sayari_analysis_{datetime.now().strftime("%Y%m%d_%H%M%S")}.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Configuration
class Config:
    """Configuration management for API credentials and parameters"""
    
    # API Endpoints
    BASE_URL = "https://api.sayari.com"
    AUTH_ENDPOINT = "/oauth/token"
    SUPPLIER_SEARCH_ENDPOINT = "/v1/trade/search/suppliers"
    UPSTREAM_ENDPOINT = "/v1/supply_chain/upstream"
    
    # Default suppliers list
    DEFAULT_SUPPLIERS = [
        "Panasonic",
        "Flex",
        "Murata",
        "Delta Electronics",
        "Samsung",
        "ABB"
    ]
    
    # HS Codes for products and components
    HS_CODES = [
        "2530",  # Mineral substances
        "2604",  # Nickel ores
        "2605",  # Cobalt ores
        "2608",  # Zinc ores
        "2613",  # Molybdenum ores
        "2614",  # Titanium ores
        "2615",  # Niobium, tantalum, vanadium or zirconium ores
        "2805",  # Rare-earth metals
        "2825",  # Hydrazine and hydroxylamine
        "2846",  # Compounds of rare-earth metals
        "8415",  # Air conditioning machines
        "8418",  # Refrigerators, freezers
        "8419",  # Machinery for temperature change
        "8471",  # Automatic data processing machines
        "8502",  # Electric generating sets
        "8504",  # Electrical transformers
        "8507",  # Electric accumulators
        "8523"   # Storage media
    ]
    
    # Component HS codes for upstream filtering
    COMPONENT_CODES = [
        "2530", "2604", "2605", "2608", "2613",
        "2614", "2615", "2805", "2846", "2825"
    ]
    
    def __init__(self):
        self.client_id = os.getenv('SAYARI_CLIENT_ID')
        self.client_secret = os.getenv('SAYARI_CLIENT_SECRET')
        if not self.client_id or not self.client_secret:
            raise ValueError("SAYARI_CLIENT_ID and SAYARI_CLIENT_SECRET must be set in environment variables or .env file")
        self.min_date = "2023-01-01"
        self.tier2_country = "CHN"


class SayariAPIClient:
    """Client for interacting with Sayari API"""
    
    def __init__(self, config: Config):
        self.config = config
        self.session = self._create_session()
        self.token = None
        self.token_expiry = None
        
    def _create_session(self) -> requests.Session:
        """Create a requests session with retry logic"""
        session = requests.Session()
        retry_strategy = Retry(
            total=3,
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504],
        )
        adapter = HTTPAdapter(max_retries=retry_strategy)
        session.mount("http://", adapter)
        session.mount("https://", adapter)
        return session
    
    def authenticate(self) -> bool:
        """Authenticate and get access token"""
        try:
            if self.token and self.token_expiry and datetime.now() < self.token_expiry:
                logger.info("Using cached token")
                return True
                
            logger.info("Authenticating with Sayari API...")
            
            auth_data = {
                "client_id": self.config.client_id,
                "client_secret": self.config.client_secret,
                "audience": "sayari.com",
                "grant_type": "client_credentials"
            }
            
            response = self.session.post(
                f"{self.config.BASE_URL}{self.config.AUTH_ENDPOINT}",
                json=auth_data,
                headers={"Content-Type": "application/json"}
            )
            
            if response.status_code == 200:
                data = response.json()
                self.token = data.get("access_token")
                expires_in = data.get("expires_in", 3600)
                self.token_expiry = datetime.now() + timedelta(seconds=expires_in - 300)
                logger.info("Authentication successful")
                return True
            else:
                logger.error(f"Authentication failed: {response.status_code} - {response.text}")
                return False
                
        except Exception as e:
            logger.error(f"Authentication error: {e}")
            return False
    
    def search_suppliers(self, supplier_name: str) -> List[Dict]:
        """Search for suppliers by name"""
        if not self.authenticate():
            return []
        
        try:
            logger.info(f"Searching for supplier: {supplier_name}")
            
            search_data = {
                "filter": {
                    "supplier_name": [supplier_name],
                    "hs_code": self.config.HS_CODES
                }
            }
            
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.token}"
            }
            
            response = self.session.post(
                f"{self.config.BASE_URL}{self.config.SUPPLIER_SEARCH_ENDPOINT}",
                json=search_data,
                headers=headers
            )
            
            if response.status_code == 200:
                data = response.json()
                suppliers = data.get("data", [])
                logger.info(f"Found {len(suppliers)} suppliers for {supplier_name}")
                return suppliers
            else:
                logger.error(f"Supplier search failed: {response.status_code} - {response.text}")
                return []
                
        except Exception as e:
            logger.error(f"Error searching suppliers: {e}")
            return []
    
    def get_upstream_supply_chain(self, entity_id: str, entity_label: str) -> Dict:
        """Get upstream supply chain for an entity"""
        if not self.authenticate():
            return {}
        
        try:
            logger.info(f"Fetching upstream supply chain for: {entity_label} ({entity_id})")
            
            # Build component parameters
            params = {
                "min_date": self.config.min_date,
                "tier2_shipment_country": self.config.tier2_country
            }
            
            # Add component codes as separate parameters
            for code in self.config.COMPONENT_CODES:
                params[f"component"] = code
            
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.token}"
            }
            
            # Construct URL with entity ID
            url = f"{self.config.BASE_URL}{self.config.UPSTREAM_ENDPOINT}/{entity_id}"
            
            response = self.session.get(
                url,
                params=params,
                headers=headers
            )
            
            if response.status_code == 200:
                data = response.json()
                logger.info(f"Successfully retrieved supply chain for {entity_label}")
                
                # Debug: Log the structure of the response
                if "data" in data:
                    paths = data.get("data", {}).get("paths", [])
                    entities = data.get("data", {}).get("entities", {})
                    logger.info(f"Supply chain contains {len(paths)} paths and {len(entities)} entities")
                    
                    # Log tier information
                    for i, path_info in enumerate(paths[:3]):  # Log first 3 paths only
                        path = path_info.get("path", [])
                        tiers = [p.get("tier") for p in path]
                        logger.info(f"Path {i+1} tiers: {tiers}")
                
                return data
            else:
                logger.warning(f"No supply chain data found for {entity_label}: {response.status_code}")
                return {}
                
        except Exception as e:
            logger.error(f"Error fetching supply chain: {e}")
            return {}


class SupplyChainAnalyzer:
    """Analyze and process supply chain data"""
    
    def __init__(self, client: SayariAPIClient):
        self.client = client
        self.results = []
    
    def extract_suppliers_by_tier(self, supply_chain_data: Dict, max_tier: int = 5) -> Dict[str, Set[str]]:
        """Extract unique suppliers for each tier from supply chain data"""
        suppliers_by_tier = {f"tier{i}": set() for i in range(2, max_tier + 1)}
        
        if not supply_chain_data or "data" not in supply_chain_data:
            return suppliers_by_tier
        
        data = supply_chain_data.get("data", {})
        paths = data.get("paths", [])
        entities = data.get("entities", {})
        
        # Process each path to extract tier information
        for path_info in paths:
            path = path_info.get("path", [])
            
            # Each element in path represents a tier
            for path_element in path:
                tier_num = path_element.get("tier")
                entity_id = path_element.get("entity_id")
                
                # Get entity label from entities dictionary
                if entity_id in entities and 2 <= tier_num <= max_tier:
                    entity_info = entities[entity_id]
                    entity_label = entity_info.get("label", f"Entity_{entity_id}")
                    suppliers_by_tier[f"tier{tier_num}"].add(entity_label)
        
        return suppliers_by_tier
    
    def analyze_supplier(self, supplier_name: str) -> List[Dict]:
        """Analyze a single supplier and its supply chain"""
        results = []
        
        # Search for supplier entities
        suppliers = self.client.search_suppliers(supplier_name)
        
        if not suppliers:
            logger.warning(f"No entities found for supplier: {supplier_name}")
            results.append({
                "supplier_name": supplier_name,
                "entity_id": "N/A",
                "map_url": "N/A",
                "entity_label": "N/A",
                "has_supply_chain": False,
                "tier2_suppliers": "",
                "tier2_count": 0,
                "tier3_suppliers": "",
                "tier3_count": 0,
                "tier4_suppliers": "",
                "tier4_count": 0,
                "tier5_suppliers": "",
                "tier5_count": 0,
                "components_found": "",
                "supply_chain_data": ""
            })
            return results
        
        # Process each entity found
        for supplier in suppliers:
            entity_id = supplier.get("id")
            entity_label = supplier.get("label", "Unknown")
            
            # Get upstream supply chain
            supply_chain = self.client.get_upstream_supply_chain(entity_id, entity_label)
            
            # Extract suppliers by tier
            suppliers_by_tier = self.extract_suppliers_by_tier(supply_chain)
            
            # Extract component information from path elements
            components = set()
            if supply_chain and "data" in supply_chain:
                data = supply_chain.get("data", {})
                paths = data.get("paths", [])
                
                for path_info in paths:
                    path = path_info.get("path", [])
                    for path_element in path:
                        components_data = path_element.get("components", [])
                        for component in components_data:
                            hs_code = component.get("hs_code")
                            if hs_code and hs_code in self.config.COMPONENT_CODES:
                                components.add(hs_code)
            
            # Prepare result
            result = {
                "supplier_name": supplier_name,
                "entity_id": entity_id,
                "map_url": f"https://map.sayari.com/resource/entity/{entity_id}",
                "entity_label": entity_label,
                "has_supply_chain": bool(supply_chain and "data" in supply_chain),
                "tier2_suppliers": "; ".join(sorted(suppliers_by_tier["tier2"])),
                "tier2_count": len(suppliers_by_tier["tier2"]),
                "tier3_suppliers": "; ".join(sorted(suppliers_by_tier["tier3"])),
                "tier3_count": len(suppliers_by_tier["tier3"]),
                "tier4_suppliers": "; ".join(sorted(suppliers_by_tier["tier4"])),
                "tier4_count": len(suppliers_by_tier["tier4"]),
                "tier5_suppliers": "; ".join(sorted(suppliers_by_tier["tier5"])),
                "tier5_count": len(suppliers_by_tier["tier5"]),
                "components_found": "; ".join(sorted(components)),
                "supply_chain_data": json.dumps(supply_chain) if supply_chain else ""
            }
            
            results.append(result)
            logger.info(f"Processed entity: {entity_label} - Supply chain: {result['has_supply_chain']}")
        
        return results
    
    def analyze_all_suppliers(self, supplier_list: List[str]) -> List[Dict]:
        """Analyze all suppliers in the list"""
        all_results = []
        
        for i, supplier in enumerate(supplier_list, 1):
            logger.info(f"Processing supplier {i}/{len(supplier_list)}: {supplier}")
            supplier_results = self.analyze_supplier(supplier)
            all_results.extend(supplier_results)
            
            # Add a small delay between requests to avoid rate limiting
            if i < len(supplier_list):
                time.sleep(1)
        
        return all_results


class CSVExporter:
    """Export results to CSV format"""
    
    @staticmethod
    def export_to_csv(results: List[Dict], filename: str = None):
        """Export results to CSV file"""
        if not results:
            logger.warning("No results to export")
            return
        
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"sayari_supply_chain_analysis_{timestamp}.csv"
        
        # Define CSV columns
        fieldnames = [
            "supplier_name",
            "entity_id",
            "map_url",
            "entity_label",
            "has_supply_chain",
            "tier2_count",
            "tier2_suppliers",
            "tier3_count",
            "tier3_suppliers",
            "tier4_count",
            "tier4_suppliers",
            "tier5_count",
            "tier5_suppliers",
            "components_found"
        ]
        
        try:
            with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames, extrasaction='ignore')
                writer.writeheader()
                writer.writerows(results)
            
            logger.info(f"Results exported to {filename}")
            
            # Print summary statistics
            total_entities = len(results)
            with_supply_chain = sum(1 for r in results if r['has_supply_chain'])
            
            print(f"\n=== Export Summary ===")
            print(f"Total entities processed: {total_entities}")
            print(f"Entities with supply chains: {with_supply_chain}")
            print(f"Entities without supply chains: {total_entities - with_supply_chain}")
            print(f"Output file: {filename}")
            
        except Exception as e:
            logger.error(f"Error exporting to CSV: {e}")


def main():
    """Main execution function"""
    parser = argparse.ArgumentParser(
        description="Analyze supply chains using Sayari API",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    parser.add_argument(
        "--supplier",
        type=str,
        help="Process a single supplier by name"
    )
    
    parser.add_argument(
        "--suppliers",
        type=str,
        nargs='+',
        help="List of suppliers to process (space-separated)"
    )
    
    parser.add_argument(
        "--all",
        action="store_true",
        help="Process all default suppliers"
    )
    
    parser.add_argument(
        "--output",
        type=str,
        help="Output CSV filename"
    )
    
    parser.add_argument(
        "--client-id",
        type=str,
        help="Sayari API client ID (overrides environment variable)"
    )
    
    parser.add_argument(
        "--client-secret",
        type=str,
        help="Sayari API client secret (overrides environment variable)"
    )
    
    args = parser.parse_args()
    
    # Initialize configuration
    config = Config()
    
    # Override credentials if provided
    if args.client_id:
        config.client_id = args.client_id
    if args.client_secret:
        config.client_secret = args.client_secret
    
    # Determine which suppliers to process
    if args.supplier:
        supplier_list = [args.supplier]
    elif args.suppliers:
        supplier_list = args.suppliers
    elif args.all:
        supplier_list = config.DEFAULT_SUPPLIERS
    else:
        print("Error: Please specify --supplier, --suppliers, or --all")
        parser.print_help()
        sys.exit(1)
    
    # Initialize API client and analyzer
    client = SayariAPIClient(config)
    analyzer = SupplyChainAnalyzer(client)
    
    print(f"\n=== Starting Sayari Supply Chain Analysis ===")
    print(f"Processing {len(supplier_list)} supplier(s): {', '.join(supplier_list)}")
    print(f"Target HS codes: {len(config.HS_CODES)} codes")
    print(f"Component codes: {len(config.COMPONENT_CODES)} codes")
    print(f"Tier 2 country filter: {config.tier2_country}")
    print(f"Date range: {config.min_date} to present\n")
    
    # Analyze suppliers
    results = analyzer.analyze_all_suppliers(supplier_list)
    
    # Export results
    if results:
        CSVExporter.export_to_csv(results, args.output)
    else:
        logger.warning("No results to export")
    
    print("\n=== Analysis Complete ===")


if __name__ == "__main__":
    main()