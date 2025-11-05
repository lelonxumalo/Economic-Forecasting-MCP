"""
Core PCE Inflation Forecasting Skill

Implements a VAR-based forecast for Core PCE inflation using multiple
economic indicators. Designed to work efficiently with MCP + code execution.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
from typing import Dict, Any, Optional
from statsmodels.tsa.api import VAR
from statsmodels.tsa.stattools import adfuller
import warnings
warnings.filterwarnings('ignore')

# Set style for professional charts
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 6)


def fetch_data(fred_server, start_date: str = "2000-01-01") -> pd.DataFrame:
    """
    Fetch all required data series from FRED
    
    Args:
        fred_server: FREDServer instance
        start_date: Start date for historical data
        
    Returns:
        DataFrame with all series
    """
    print("Fetching data from FRED...")
    
    series_to_fetch = {
        'PCEPILFE': 'core_pce',
        'UNRATE': 'unemployment', 
        'AHETPI': 'wages',
        'IR': 'import_prices',
        'DGS10': 'treasury_10y'
    }
    
    data = {}
    for fred_id, col_name in series_to_fetch.items():
        try:
            series = fred_server.get_series(fred_id, start_date=start_date)
            data[col_name] = series
        except Exception as e:
            print(f"Warning: Could not fetch {fred_id}: {e}")
    
    df = pd.DataFrame(data)
    print(f"Fetched data from {df.index[0]} to {df.index[-1]}")
    print(f"Shape: {df.shape}")
    
    return df


def transform_data(df: pd.DataFrame, nairu: float = 4.0) -> pd.DataFrame:
    """
    Transform raw data into modeling-ready format
    
    Args:
        df: Raw data DataFrame
        nairu: Non-Accelerating Inflation Rate of Unemployment assumption
        
    Returns:
        Transformed DataFrame with stationary series
    """
    print("\nTransforming data...")
    
    transformed = pd.DataFrame(index=df.index)
    
    # Core PCE: Year-over-year % change
    transformed['inflation_yoy'] = df['core_pce'].pct_change(12) * 100
    
    # Unemployment gap (actual - NAIRU)
    transformed['u_gap'] = df['unemployment'] - nairu
    
    # Wage growth: Year-over-year % change
    transformed['wage_growth'] = df['wages'].pct_change(12) * 100
    
    # Import price growth: Year-over-year % change
    if 'import_prices' in df.columns:
        transformed['import_growth'] = df['import_prices'].pct_change(12) * 100
    
    # Treasury rate as inflation expectations proxy (level)
    transformed['treasury_rate'] = df['treasury_10y']
    
    # Drop NaN values from transformations
    transformed = transformed.dropna()
    
    print(f"Transformed data shape: {transformed.shape}")
    print(f"Latest values:")
    print(transformed.tail(1).T)
    
    return transformed


def check_stationarity(df: pd.DataFrame) -> Dict[str, bool]:
    """
    Check if series are stationary using Augmented Dickey-Fuller test
    
    Args:
        df: DataFrame with series to test
        
    Returns:
        Dictionary with stationarity results
    """
    results = {}
    
    for col in df.columns:
        adf_result = adfuller(df[col].dropna())
        is_stationary = adf_result[1] < 0.05  # p-value < 0.05
        results[col] = is_stationary
    
    return results


def estimate_model(df: pd.DataFrame, lags: int = 4) -> VAR:
    """
    Estimate VAR model
    
    Args:
        df: Transformed data
        lags: Number of lags to include
        
    Returns:
        Fitted VAR model
    """
    print(f"\nEstimating VAR({lags}) model...")
    
    # Select core variables for VAR
    var_data = df[['inflation_yoy', 'u_gap', 'wage_growth']].dropna()
    
    # Fit VAR model
    model = VAR(var_data)
    results = model.fit(lags)
    
    print("Model estimation complete")
    print(f"AIC: {results.aic:.2f}")
    print(f"BIC: {results.bic:.2f}")
    
    return results


def generate_forecast(
    results: VAR,
    periods: int = 8,
    conf_level: float = 0.80
) -> Dict[str, pd.DataFrame]:
    """
    Generate forecast from fitted model
    
    Args:
        results: Fitted VAR model
        periods: Number of periods to forecast
        conf_level: Confidence level for intervals
        
    Returns:
        Dictionary with forecast DataFrame and confidence intervals
    """
    print(f"\nGenerating {periods}-period forecast...")
    
    # Get forecast
    forecast = results.forecast(results.endog[-results.k_ar:], steps=periods)
    
    # Create forecast index (quarterly)
    last_date = results.endog_names  # This is a placeholder - in real implementation use actual dates
    forecast_dates = pd.date_range(
        start=pd.Timestamp.now(),
        periods=periods,
        freq='Q'
    )
    
    # Create forecast DataFrame
    forecast_df = pd.DataFrame(
        forecast,
        columns=results.names,
        index=forecast_dates
    )
    
    # Get confidence intervals (simplified - actual implementation would use forecast_interval)
    std_errors = np.std(results.resid, axis=0)
    z_score = 1.28 if conf_level == 0.80 else 1.96  # 80% or 95%
    
    lower_bound = forecast_df.copy()
    upper_bound = forecast_df.copy()
    
    for i, col in enumerate(forecast_df.columns):
        lower_bound[col] = forecast_df[col] - z_score * std_errors[i]
        upper_bound[col] = forecast_df[col] + z_score * std_errors[i]
    
    print(f"Inflation forecast for final period: {forecast_df['inflation_yoy'].iloc[-1]:.2f}%")
    
    return {
        'forecast': forecast_df,
        'lower': lower_bound,
        'upper': upper_bound
    }


def create_visualization(
    historical: pd.DataFrame,
    forecast_data: Dict[str, pd.DataFrame],
    output_path: str = "./workspace/core_pce_forecast.png"
) -> str:
    """
    Create forecast visualization
    
    Args:
        historical: Historical data
        forecast_data: Dictionary with forecast, lower, upper bounds
        output_path: Path to save chart
        
    Returns:
        Path to saved chart
    """
    print("\nCreating visualization...")
    
    fig, ax = plt.subplots(figsize=(14, 7))
    
    # Plot historical data (last 40 observations)
    hist_to_plot = historical['inflation_yoy'].iloc[-40:]
    ax.plot(hist_to_plot.index, hist_to_plot.values,
            label='Actual', linewidth=2, color='#2C3E50')
    
    # Plot forecast
    forecast = forecast_data['forecast']['inflation_yoy']
    ax.plot(forecast.index, forecast.values,
            label='Forecast', linewidth=2, linestyle='--',
            color='#E74C3C')
    
    # Add confidence interval
    lower = forecast_data['lower']['inflation_yoy']
    upper = forecast_data['upper']['inflation_yoy']
    ax.fill_between(forecast.index, lower, upper,
                     alpha=0.3, color='#E74C3C',
                     label='80% Confidence Interval')
    
    # Add Fed's 2% target
    ax.axhline(y=2.0, color='#27AE60', linestyle=':',
               linewidth=2, label='Fed 2% Target')
    
    # Formatting
    ax.set_title('Core PCE Inflation Forecast', fontsize=16, fontweight='bold')
    ax.set_ylabel('Year-over-Year % Change', fontsize=12)
    ax.set_xlabel('Date', fontsize=12)
    ax.legend(loc='best', frameon=True, fontsize=10)
    ax.grid(True, alpha=0.3)
    
    # Add current date annotation
    ax.text(0.02, 0.98, f'Generated: {datetime.now().strftime("%Y-%m-%d")}',
            transform=ax.transAxes, fontsize=9,
            verticalalignment='top', style='italic')
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    print(f"Chart saved to: {output_path}")
    
    return output_path


def run_forecast(
    fred_server,
    forecast_periods: int = 8,
    start_date: str = "2000-01-01",
    output_dir: str = "./workspace"
) -> Dict[str, Any]:
    """
    Main function to run complete forecast workflow
    
    Args:
        fred_server: FREDServer instance
        forecast_periods: Number of quarters to forecast
        start_date: Historical data start date
        output_dir: Directory for outputs
        
    Returns:
        Dictionary with forecast results and metadata
    """
    print("=" * 60)
    print("CORE PCE INFLATION FORECAST")
    print("=" * 60)
    
    # Step 1: Fetch data
    raw_data = fetch_data(fred_server, start_date)
    
    # Step 2: Transform data
    transformed_data = transform_data(raw_data)
    
    # Step 3: Check stationarity
    stationarity = check_stationarity(transformed_data)
    print(f"\nStationarity check: {stationarity}")
    
    # Step 4: Estimate model
    var_results = estimate_model(transformed_data, lags=4)
    
    # Step 5: Generate forecast
    forecast_data = generate_forecast(var_results, periods=forecast_periods)
    
    # Step 6: Create visualization
    chart_path = create_visualization(
        transformed_data,
        forecast_data,
        output_path=f"{output_dir}/core_pce_forecast_{datetime.now().strftime('%Y%m%d')}.png"
    )
    
    # Step 7: Compile results
    current_inflation = transformed_data['inflation_yoy'].iloc[-1]
    forecast_final = forecast_data['forecast']['inflation_yoy'].iloc[-1]
    
    results = {
        'current_inflation': current_inflation,
        'forecast': {
            f"Q{i+1}": forecast_data['forecast']['inflation_yoy'].iloc[i]
            for i in range(len(forecast_data['forecast']))
        },
        'confidence_intervals': {
            f"Q{i+1}": {
                'lower': forecast_data['lower']['inflation_yoy'].iloc[i],
                'upper': forecast_data['upper']['inflation_yoy'].iloc[i]
            }
            for i in range(len(forecast_data['forecast']))
        },
        'chart_path': chart_path,
        'model_aic': var_results.aic,
        'model_bic': var_results.bic,
        'data_through': transformed_data.index[-1].strftime('%Y-%m-%d'),
        'generated_at': datetime.now().isoformat()
    }
    
    print("\n" + "=" * 60)
    print("FORECAST SUMMARY")
    print("=" * 60)
    print(f"Current inflation: {current_inflation:.2f}%")
    print(f"Forecast (final period): {forecast_final:.2f}%")
    print(f"Distance from Fed target: {abs(forecast_final - 2.0):.2f}pp")
    print(f"Chart saved to: {chart_path}")
    print("=" * 60)
    
    return results


if __name__ == "__main__":
    # Test the skill
    import sys
    sys.path.append('../..')
    from servers.fred import FREDServer
    
    fred = FREDServer()
    result = run_forecast(fred, forecast_periods=8)
    
    print("\nFull results:")
    for key, value in result.items():
        if key not in ['forecast', 'confidence_intervals']:
            print(f"  {key}: {value}")
