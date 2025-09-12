# Sayari Supply Chain Analysis GUI - Enhanced Version

A comprehensive Flask web application for analyzing supplier networks using the Sayari API with advanced filtering capabilities.

## 🆕 New Features

### Filter Segmentation
- **Trade Search Filters**: For finding supplier entities in trade data
- **Supply Chain Filters**: For upstream supply chain traversal
- Clear visual separation between filter types

### Enhanced Input Options
- **Custom Supplier Names**: Enter any supplier names via text input
- **Custom HS Codes**: Add any 4-digit HS codes for products/components
- **Multi-tier Country Filters**: Set different countries for different tiers
- **Risk Factor Filtering**: Include/exclude suppliers by risk factors
- **Advanced Parameters**: Control analysis depth, result limits, and more

## 🔍 Filter Categories

### Trade Search Filters
Used to find supplier entities in Sayari's trade database:

- **Supplier Names**: 
  - Default suppliers (checkboxes)
  - Custom supplier names (text input)
- **HS Codes**: 
  - Product categories (Batteries, Data Storage, Cooling, Power)
  - Custom HS codes (text input)
- **Shipment Countries**: Geographic filters for trade data

### Supply Chain Filters  
Used for upstream supply chain traversal:

- **Component HS Codes**: Critical components to track
- **Tier-Specific Countries**: Different countries for each tier
- **Risk Factors**: Include/exclude by risk factors
- **Analysis Parameters**: Depth, limits, date ranges

## 🚀 Getting Started

### Prerequisites
```bash
pip install -r requirements.txt
```

### Environment Setup
1. Copy the example environment file:
```bash
cp .env.example .env
```

2. Add your Sayari API credentials to `.env`:
```bash
SAYARI_CLIENT_ID=your-client-id-here
SAYARI_CLIENT_SECRET=your-client-secret-here
```

### Run the Application
```bash
python app.py
```
Access at: http://localhost:5001

## 📋 Usage Guide

### 1. API Status
- Credentials are automatically loaded from environment variables
- Click "Test Connection" to verify API connectivity

### 2. Configure Trade Search Filters
- **Suppliers**: Select default suppliers or add custom names
- **HS Codes**: Choose product categories or enter custom codes
- **Countries**: Optional shipment country filters

### 3. Configure Supply Chain Filters
- **Components**: Select component categories or add custom codes
- **Tier Countries**: Set countries for tier 2, or use custom tier format
- **Risk Factors**: Include/exclude specific risk factors
- **Parameters**: Set analysis depth and result limits

### 4. Review Configuration
The "Current Configuration" summary shows your active filters.

### 5. Start Analysis
Click "Start Analysis" and monitor real-time progress.

## 🎛️ Input Formats

### Custom Suppliers
```
Apple Inc
Microsoft Corporation
Tesla, SpaceX
```

### Custom HS Codes
```
8507
8471
2604, 2605, 2608
```

### Custom Tier Countries
```
tier3: USA, DEU
tier4: JPN, KOR
tier5: SGP, TWN
```

### Risk Factors
```
sanctioned
high_risk_geography
forced_labor
```

## 📊 Output Features

### Results Display
- Summary cards with tier statistics
- Detailed results table
- CSV download functionality
- Real-time progress tracking

### CSV Export
Includes all tier information (2-5) with:
- Entity details
- Supplier counts per tier
- Supplier names per tier
- Component HS codes found
- Applied filters for reference

## 🔧 Advanced Features

### Validation
- Automatic input validation for HS codes (4-digit format)
- Date range validation
- Required field checking

### Filter Management
- Reset all filters to defaults
- Real-time configuration summary
- Segmented filter organization

### Progress Tracking
- Live progress bar
- Streaming status messages
- Error handling and recovery

## 📚 API Reference

### Supported Sayari Filters

**Trade Search (`/v1/trade/search/suppliers`)**:
- `supplier_name`: Company names to search
- `hs_code`: Product classification codes
- `shipment_country`: Countries for trade shipments

**Supply Chain (`/v1/supply_chain/upstream/{entity_id}`)**:
- `component`: HS codes for components
- `risk`/`-risk`: Include/exclude risk factors  
- `tier2_shipment_country`: Countries for tier 2
- `tier3_shipment_country`: Countries for tier 3
- `max_depth`: Analysis depth (1-4)
- `limit`: Maximum results
- `min_date`/`max_date`: Date range

## 🛠️ Technical Details

### Architecture
- **Frontend**: HTML5, CSS3, JavaScript (ES6+)
- **Backend**: Flask, Python 3.7+
- **API**: Sayari REST API
- **Real-time**: Server-Sent Events for progress

### File Structure
```
├── app.py                 # Flask application
├── templates/
│   └── index.html        # Main UI template
├── sayari_supply_chain.py # Core analysis logic
├── requirements.txt       # Dependencies
└── README_GUI_updated.md  # This file
```

## 🔍 Troubleshooting

### Common Issues
1. **No tier data**: Check if API response structure matches expectations
2. **Authentication errors**: Verify credentials and test connection
3. **Filter errors**: Ensure HS codes are 4 digits
4. **Empty results**: Check date ranges and geographic filters

### Debug Features
- Console logging for API responses
- Detailed progress messages
- Filter summary validation
- Response structure logging

## 📈 Performance Tips

1. **Limit Suppliers**: Process 3-5 suppliers per batch for optimal performance
2. **Date Ranges**: Use specific date ranges to reduce data volume
3. **Geographic Filters**: Narrow country filters to focus results
4. **Result Limits**: Set reasonable limits (100-1000) for faster processing

## 🔐 Security

- Credentials are handled securely in memory only
- No persistent storage of API keys
- Input validation prevents injection attacks
- Rate limiting built into API client