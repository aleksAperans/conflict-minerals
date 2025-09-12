# Sayari Supply Chain Analysis Script

A Python script for analyzing supply chains of tier 1 suppliers using the Sayari API, tracking suppliers across multiple tiers (2-5) and identifying critical components.

## Features

- **Multi-tier Supply Chain Analysis**: Tracks suppliers from tier 2 through tier 5
- **Batch Processing**: Analyze single or multiple suppliers
- **Component Tracking**: Identifies critical minerals and components (HS codes)
- **CSV Export**: Comprehensive output with filtering capabilities
- **Authentication Management**: Automatic token refresh and caching
- **Error Handling**: Robust retry logic and comprehensive logging

## Installation

```bash
# Ensure Python 3.7+ is installed
python --version

# Install required dependencies
pip install requests
```

## Configuration

### Environment Variables (Recommended)
```bash
export SAYARI_CLIENT_ID="your_client_id"
export SAYARI_CLIENT_SECRET="your_client_secret"
```

### Default Credentials
The script includes default credentials in the code (for testing only).

## Usage

### Process All Default Suppliers
```bash
python sayari_supply_chain.py --all
```

### Process Single Supplier
```bash
python sayari_supply_chain.py --supplier "Panasonic"
```

### Process Multiple Suppliers
```bash
python sayari_supply_chain.py --suppliers "Panasonic" "Samsung" "Flex"
```

### Custom Output File
```bash
python sayari_supply_chain.py --all --output my_analysis.csv
```

### Override Credentials
```bash
python sayari_supply_chain.py --all \
    --client-id "your_id" \
    --client-secret "your_secret"
```

## Output Format

The CSV output includes:

| Column | Description |
|--------|-------------|
| supplier_name | Original supplier name searched |
| entity_id | Unique Sayari entity ID |
| entity_label | Official entity name in Sayari |
| has_supply_chain | Boolean indicating if supply chain data exists |
| tier2_count | Number of tier 2 suppliers |
| tier2_suppliers | Semicolon-separated list of tier 2 suppliers |
| tier3_count | Number of tier 3 suppliers |
| tier3_suppliers | Semicolon-separated list of tier 3 suppliers |
| tier4_count | Number of tier 4 suppliers |
| tier4_suppliers | Semicolon-separated list of tier 4 suppliers |
| tier5_count | Number of tier 5 suppliers |
| tier5_suppliers | Semicolon-separated list of tier 5 suppliers |
| components_found | HS codes of critical components identified |

## Default Suppliers

- Panasonic
- Flex
- Murata
- Delta Electronics
- Samsung
- ABB

## Tracked HS Codes

### Products
- 8507: Batteries
- 8471: Data processing machines
- 8523: Storage media
- 8415: Air conditioning
- 8418: Refrigeration equipment
- 8419: Industrial cooling
- 8504: Power conversion
- 8502: Power generation

### Critical Components
- 2530: Mineral substances
- 2604: Nickel ores
- 2605: Cobalt ores
- 2608: Zinc ores
- 2613: Molybdenum ores
- 2614: Titanium ores
- 2615: Niobium, tantalum, vanadium ores
- 2805: Rare-earth metals
- 2846: Rare-earth compounds
- 2825: Metal oxides and hydroxides

## Logging

The script creates detailed logs:
- Console output for real-time progress
- Log file: `sayari_analysis_YYYYMMDD_HHMMSS.log`

## Examples

### Analyze Panasonic Only
```bash
python sayari_supply_chain.py --supplier "Panasonic"
```

### Batch Analysis with Custom Output
```bash
python sayari_supply_chain.py \
    --suppliers "Panasonic" "Samsung" "ABB" \
    --output supply_chain_Q1_2024.csv
```

### Full Analysis of Default Suppliers
```bash
python sayari_supply_chain.py --all
```

## Troubleshooting

### Authentication Issues
- Verify credentials are correct
- Check token expiration (automatically handled)
- Ensure API access is enabled for your account

### No Supply Chain Data
- Entity may not have upstream suppliers in the specified region (China)
- Date range may be too restrictive (default: 2023-01-01)
- HS codes may not match the entity's trade activities

### Rate Limiting
- Script includes 1-second delays between supplier requests
- Automatic retry logic for failed requests
- Consider processing in smaller batches if issues persist

## API Documentation

For more details on the Sayari API:
- [Sayari API Documentation](https://documentation.sayari.com/api/)
- [Supply Chain Endpoints](https://documentation.sayari.com/api/api-reference/supply-chain/)
- [Trade Search Endpoints](https://documentation.sayari.com/api/api-reference/trade/)