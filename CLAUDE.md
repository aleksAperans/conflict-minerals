# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a Python Flask application for analyzing supplier supply chains using the Sayari API. The application focuses on conflict mineral analysis and supply chain risk assessment across multiple tiers (2-5) of suppliers. It includes both a command-line interface and a web GUI.

## Core Commands

### Running the Application
```bash
# Start the web GUI
python app.py
# Access at http://localhost:5001

# Or use the convenience script
./run_gui.sh
```

### Command Line Analysis
```bash
# Analyze all default suppliers
python sayari_supply_chain.py --all

# Analyze single supplier
python sayari_supply_chain.py --supplier "Panasonic"

# Analyze multiple suppliers
python sayari_supply_chain.py --suppliers "Panasonic" "Samsung" "Flex"

# Test tier extraction logic
python test_tier_extraction.py
```

### Environment Setup
```bash
# Install dependencies
pip install -r requirements.txt

# Copy environment template
cp .env.example .env
# Edit .env with actual Sayari API credentials
```

## Architecture

### Core Components

- **`app.py`**: Flask web application providing interactive GUI for supply chain analysis
- **`sayari_supply_chain.py`**: Core analysis engine with three main classes:
  - `Config`: API configuration and default parameters
  - `SayariAPIClient`: Handles authentication and API requests
  - `SupplyChainAnalyzer`: Orchestrates multi-tier supply chain analysis
- **`templates/index.html`**: Single-page web interface with real-time progress tracking

### Key Classes and Functions

- `SayariAPIClient.authenticate()`: Manages OAuth token lifecycle
- `SupplyChainAnalyzer.analyze_supplier()`: Main analysis workflow for individual suppliers
- `SupplyChainAnalyzer.get_upstream_supply_chain()`: Recursive tier analysis
- Flask routes in `app.py` handle GUI interactions and streaming responses

### Data Flow

1. **Supplier Discovery**: Uses `/v1/trade/search/suppliers` to find entity IDs by name and HS codes
2. **Supply Chain Analysis**: Queries `/v1/supply_chain/upstream/{entity_id}` for each tier
3. **Tier Processing**: Extracts tier 2-5 suppliers and component HS codes from nested JSON responses
4. **Export**: Aggregates results into CSV format with tier statistics

## Configuration Files

- **`config.json`**: Contains presets for HS codes, suppliers, countries, and risk factors used in analysis
- **`.env`**: Stores Sayari API credentials (`SAYARI_CLIENT_ID`, `SAYARI_CLIENT_SECRET`) and Flask configuration
- **`requirements.txt`**: Python dependencies (Flask, requests, python-dotenv, flask-cors)

## Key Features

### Multi-Tier Analysis
- Tracks suppliers from tier 2 through tier 5
- Configurable analysis depth (max_depth parameter)
- China-focused tier 2 analysis by default

### Conflict Mineral Tracking
- Monitors critical HS codes for conflict minerals (2530, 2604, 2605, 2608, etc.)
- Product categories (batteries 8507, data processing 8471, etc.)
- Risk factor filtering (sanctioned entities, forced labor, etc.)

### Web GUI Features
- Real-time progress tracking via Server-Sent Events
- Filter segmentation (trade search vs supply chain filters)
- Custom input fields for suppliers, HS codes, and tier countries
- CSV export with comprehensive tier statistics

## Testing

Use `test_tier_extraction.py` to verify the tier extraction logic works correctly with the Sayari API response format.

## Output Format

CSV exports include:
- Entity identification (supplier_name, entity_id, entity_label)
- Tier statistics (tier2_count through tier5_count)
- Supplier lists per tier (semicolon-separated)
- Component HS codes found during analysis
- Applied filter configuration for reference