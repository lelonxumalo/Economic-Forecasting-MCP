# Quick Start Guide

Get up and running with the Economic Forecasting MCP system in 5 minutes.

## Prerequisites

- Python 3.9 or higher
- FRED API key (free from https://fred.stlouisfed.org/docs/api/api_key.html)

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/yourusername/economic-forecasting-mcp.git
cd economic-forecasting-mcp
```

### 2. Create virtual environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

Or for development:
```bash
pip install -e ".[dev]"
```

### 4. Set up environment variables

```bash
cp .env.example .env
```

Edit `.env` and add your FRED API key:
```
FRED_API_KEY=your_actual_api_key_here
```

To get a FRED API key:
1. Go to https://fred.stlouisfed.org/docs/api/api_key.html
2. Click "Request API Key"
3. Fill out the simple form (takes 2 minutes)
4. Copy your key to `.env`

## Running Your First Forecast

### Option 1: Demo Script

```bash
python examples/demo_forecast.py
```

This will:
- Show comparison between traditional and MCP approaches
- Run a Core PCE inflation forecast
- Generate a chart in `workspace/`
- Display token efficiency metrics

### Option 2: Jupyter Notebook

```bash
jupyter notebook examples/demo_notebook.ipynb
```

The notebook provides an interactive walkthrough of:
- Understanding the efficiency problem
- Using the FRED MCP server
- Running forecasts step-by-step
- Analyzing results

### Option 3: Python REPL

```python
from servers.fred import FREDServer
from skills.core_pce_forecast.forecast import run_forecast

# Initialize server
fred = FREDServer()

# Run forecast
result = run_forecast(
    fred_server=fred,
    forecast_periods=8,
    output_dir="./workspace"
)

# Check results
print(f"Current inflation: {result['current_inflation']:.2f}%")
print(f"2-year forecast: {result['forecast']['Q8']:.2f}%")
```

## Expected Output

After running a forecast, you should see:

```
==============================================================
CORE PCE INFLATION FORECAST
==============================================================

Fetching data from FRED...
Fetched data from 2000-01-01 to 2025-10-01
Shape: (310, 5)

Transforming data...
Transformed data shape: (297, 5)

Estimating VAR(4) model...
Model estimation complete
AIC: 245.32
BIC: 298.45

Generating 8-period forecast...
Forecast for final period: 2.35%

Creating visualization...
Chart saved to: ./workspace/core_pce_forecast_20251104.png

==============================================================
FORECAST SUMMARY
==============================================================
Current inflation: 2.73%
Forecast (final period): 2.35%
Distance from Fed target: 0.35pp
Chart saved to: ./workspace/core_pce_forecast_20251104.png
==============================================================
```

And a professional-looking chart showing historical inflation and your forecast with confidence intervals.

## Verifying the Setup

Test that everything works:

```bash
# Test FRED server connection
python -c "from servers.fred import FREDServer; fred = FREDServer(); print('✓ FRED server works')"

# Test data fetch
python -c "from servers.fred import FREDServer; fred = FREDServer(); data = fred.get_series('PCEPILFE'); print(f'✓ Fetched {len(data)} observations')"
```

## Troubleshooting

### "FRED_API_KEY not found"
- Make sure you created `.env` file (copied from `.env.example`)
- Make sure you added your actual API key
- Make sure `.env` is in the project root directory

### "Module not found"
- Activate your virtual environment: `source venv/bin/activate`
- Install dependencies: `pip install -r requirements.txt`

### "No data returned from FRED"
- Check your API key is valid
- Check you're not exceeding FRED's rate limits (120 calls/minute)
- Try with a simpler series first: `fred.get_series('UNRATE')`

### Charts not displaying
- Make sure `workspace/` directory exists
- Check file permissions
- For Jupyter, try: `%matplotlib inline`

## Next Steps

Now that you have the basics working:

1. **Explore the code**:
   - `servers/fred/server.py` - MCP server implementation
   - `skills/core-pce-forecast/forecast.py` - Forecasting logic
   - `skills/core-pce-forecast/SKILL.md` - Methodology documentation

2. **Customize the forecast**:
   - Adjust forecast horizon: `forecast_periods=12` (3 years)
   - Change historical window: `start_date="2010-01-01"`
   - Modify model specification in `forecast.py`

3. **Add your own skills**:
   - Create new folder in `skills/`
   - Add `SKILL.md` with methodology
   - Implement forecast logic
   - See `docs/CREATING_SKILLS.md` (coming soon)

4. **Prepare for applications**:
   - Read `docs/JOB_APPLICATIONS.md`
   - Push to your GitHub
   - Add to your resume/LinkedIn
   - Write a blog post

## Getting Help

- **Issues**: Open an issue on GitHub
- **Questions**: Check existing issues or start a discussion
- **Contributions**: Pull requests welcome!

## What's Next?

See the [full README](README.md) for:
- Detailed architecture explanation
- Token efficiency analysis
- Production deployment considerations
- Contributing guidelines
