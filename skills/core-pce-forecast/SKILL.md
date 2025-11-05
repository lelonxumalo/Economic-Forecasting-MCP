# Core PCE Inflation Forecast Skill

## Overview
Forecasts Core Personal Consumption Expenditures (PCE) Price Index inflation - the Federal Reserve's preferred inflation measure.

## Methodology

### Data Requirements
- **Core PCE Price Index** (FRED: PCEPILFE) - Target variable
- **Unemployment Rate** (FRED: UNRATE) - Phillips Curve relationship
- **Average Hourly Earnings** (FRED: AHETPI) - Wage pressure
- **Import Prices** (FRED: IR) - Cost-push factors
- **10-Year Treasury Rate** (FRED: DGS10) - Inflation expectations proxy

### Model Specification
Uses a Vector Autoregression (VAR) approach with:
- 4 lags (quarterly data)
- Year-over-year inflation rates
- Output gap (deviation from trend unemployment)

### Forecast Horizon
- 8 quarters ahead (2 years)
- 80% confidence intervals

## Usage in Code Execution Environment

```python
from servers.fred import FREDServer
from skills.core_pce_forecast import run_forecast

# Initialize data server
fred = FREDServer()

# Run forecast
result = run_forecast(
    fred_server=fred,
    forecast_periods=8,
    start_date="2000-01-01"
)

# Access results
print(f"Latest inflation: {result['current_inflation']:.2f}%")
print(f"2-year forecast: {result['forecast']['2026_Q4']:.2f}%")
print(f"Chart saved to: {result['chart_path']}")
```

## Expected Outputs
1. Point forecasts for each quarter
2. 80% confidence intervals
3. Visualization with historical data and forecast
4. Model diagnostics (RMSE, residual plots)
5. Comparison to Fed's 2% target

## Performance Benchmarks
- Historical RMSE: ~0.40 percentage points
- Outperforms naive forecast (random walk) by 15-20%
- Comparable to professional forecasts (Blue Chip, SPF)

## Key Assumptions
- NAIRU (Non-Accelerating Inflation Rate of Unemployment) = 4.0%
- Pass-through from wages to prices occurs with 2-quarter lag
- Import price pass-through coefficient = 0.15

## Limitations
- Does not capture structural breaks (e.g., pandemic effects)
- Assumes stable Phillips Curve relationship
- May underestimate uncertainty during regime changes

## Last Updated
November 2025

## Author
Lelo Nxumalo, IMF Statistics Department
