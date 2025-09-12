# Conflict Minerals Supply Chain Analysis

A Python Flask application for analyzing supplier supply chains using the Sayari API, with a focus on conflict mineral analysis and supply chain risk assessment across multiple tiers of suppliers.

## 🚀 Quick Start

### Prerequisites
- Python 3.7+
- Sayari API credentials ([Get them here](https://sayari.com))

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/aleksAperans/conflict-minerals.git
cd conflict-minerals
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Set up environment variables**
```bash
cp .env.example .env
# Edit .env with your actual Sayari API credentials
```

4. **Run the application**
```bash
# Web GUI (recommended)
python app.py
# Access at http://localhost:5001

# Or use convenience script
./run_gui.sh
```

## 🔍 Features

### Web GUI
- **Interactive Analysis**: Real-time supply chain analysis with progress tracking
- **Multi-Tier Tracking**: Analyze suppliers from tier 2 through tier 5
- **Flexible Filtering**: Configure trade search and supply chain filters separately
- **Custom Inputs**: Add custom suppliers, HS codes, and geographic filters
- **Risk Assessment**: Include/exclude suppliers by risk factors
- **CSV Export**: Download comprehensive results with tier statistics

### Command Line Interface
```bash
# Analyze all default suppliers
python sayari_supply_chain.py --all

# Analyze specific supplier
python sayari_supply_chain.py --supplier "Panasonic"

# Analyze multiple suppliers
python sayari_supply_chain.py --suppliers "Panasonic" "Samsung" "Flex"
```

## 📊 Conflict Mineral Tracking

The application monitors critical HS codes for conflict minerals and components:

### Conflict Minerals
- **2530**: Mineral substances
- **2604**: Nickel ores  
- **2605**: Cobalt ores
- **2608**: Zinc ores
- **2613-2615**: Molybdenum, titanium, niobium/tantalum ores
- **2805**: Rare-earth metals
- **2825**: Metal oxides and hydroxides
- **2846**: Rare-earth compounds

### Product Categories
- **8507**: Batteries
- **8471**: Data processing machines
- **8523**: Storage media
- **8415-8419**: Cooling and refrigeration equipment
- **8502-8504**: Power generation and conversion

## 🏗️ Architecture

- **`app.py`**: Flask web application with real-time GUI
- **`sayari_supply_chain.py`**: Core analysis engine with API client
- **`config.json`**: Configuration presets for analysis parameters
- **`templates/index.html`**: Interactive web interface

## 📈 Output

### CSV Export Fields
- Entity identification (supplier_name, entity_id, entity_label)
- Supply chain status and tier statistics (tier2_count through tier5_count)
- Detailed supplier lists per tier (semicolon-separated)
- Component HS codes discovered during analysis
- Applied filter configuration for reference

### Analysis Scope
- **Geographic Focus**: Configurable by tier (default: China for tier 2)
- **Date Range**: Configurable analysis period (default: 2023-01-01)
- **Risk Factors**: Sanctioned entities, forced labor, environmental violations
- **Depth Control**: Maximum analysis depth (1-4 tiers)

## 🔧 Configuration

### Environment Variables
```bash
# Sayari API
SAYARI_CLIENT_ID=your-client-id-here
SAYARI_CLIENT_SECRET=your-client-secret-here

# Flask
FLASK_SECRET_KEY=your-secret-key-here
FLASK_DEBUG=True
FLASK_PORT=5001
```

### Default Suppliers
- Panasonic
- Flex
- Murata
- Delta Electronics
- Samsung
- ABB

## 🧪 Testing

```bash
# Test tier extraction logic
python test_tier_extraction.py
```

## 📚 Documentation

- [Web GUI Documentation](README_GUI_updated.md) - Detailed GUI usage guide
- [CLI Documentation](README_sayari.md) - Command-line interface reference
- [CLAUDE.md](CLAUDE.md) - Development guidance for Claude Code

## 🔐 Security

- API credentials are stored in environment variables
- No sensitive data is committed to the repository
- Input validation prevents injection attacks
- Rate limiting and retry logic for API stability

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is provided as-is for supply chain analysis purposes.