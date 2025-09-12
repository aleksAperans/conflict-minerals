#!/usr/bin/env python3
"""
Test script to verify tier extraction logic works correctly
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from sayari_supply_chain import Config, SayariAPIClient, SupplyChainAnalyzer

def test_single_supplier():
    """Test analyzing a single supplier"""
    print("Testing Sayari API with improved tier extraction...")
    
    # Initialize
    config = Config()
    client = SayariAPIClient(config)
    analyzer = SupplyChainAnalyzer(client)
    
    # Test with a single supplier
    test_supplier = "Panasonic"
    print(f"\nTesting with: {test_supplier}")
    
    results = analyzer.analyze_supplier(test_supplier)
    
    # Display results
    for result in results:
        print(f"\n=== {result['entity_label']} ===")
        print(f"Entity ID: {result['entity_id']}")
        print(f"Has supply chain: {result['has_supply_chain']}")
        print(f"Tier 2 suppliers: {result['tier2_count']} - {result['tier2_suppliers'][:100]}...")
        print(f"Tier 3 suppliers: {result['tier3_count']} - {result['tier3_suppliers'][:100]}...")
        print(f"Tier 4 suppliers: {result['tier4_count']} - {result['tier4_suppliers'][:100]}...")
        print(f"Tier 5 suppliers: {result['tier5_count']} - {result['tier5_suppliers'][:100]}...")
        print(f"Components found: {result['components_found']}")
        
        # Show some stats
        total_suppliers = sum([
            result['tier2_count'],
            result['tier3_count'], 
            result['tier4_count'],
            result['tier5_count']
        ])
        print(f"Total suppliers across all tiers: {total_suppliers}")
        
        if total_suppliers == 0:
            print("⚠️  WARNING: No suppliers found in any tier. Check API response structure.")
        else:
            print("✅ SUCCESS: Found suppliers in supply chain tiers!")

if __name__ == "__main__":
    test_single_supplier()