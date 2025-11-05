"""
Tests for FRED MCP Server

Run with: pytest tests/test_fred_server.py
"""

import pytest
import pandas as pd
from datetime import datetime
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Skip tests if no API key
pytestmark = pytest.mark.skipif(
    not os.getenv("FRED_API_KEY"),
    reason="FRED_API_KEY not set in environment"
)


@pytest.fixture
def fred_server():
    """Fixture to create FRED server instance"""
    from servers.fred import FREDServer
    return FREDServer()


def test_fred_server_initialization(fred_server):
    """Test that FRED server initializes correctly"""
    assert fred_server.name == "fred"
    assert fred_server.api_key is not None
    assert fred_server.fred is not None


def test_get_series(fred_server):
    """Test fetching a series from FRED"""
    # Fetch unemployment rate
    data = fred_server.get_series('UNRATE', start_date='2020-01-01')
    
    assert isinstance(data, pd.Series)
    assert len(data) > 0
    assert data.index[0] >= pd.Timestamp('2020-01-01')
    

def test_get_series_with_date_range(fred_server):
    """Test fetching series with specific date range"""
    data = fred_server.get_series(
        'PCEPILFE',
        start_date='2023-01-01',
        end_date='2023-12-31'
    )
    
    assert isinstance(data, pd.Series)
    assert data.index[0] >= pd.Timestamp('2023-01-01')
    assert data.index[-1] <= pd.Timestamp('2023-12-31')


def test_get_series_info(fred_server):
    """Test getting series metadata"""
    info = fred_server.get_series_info('PCEPILFE')
    
    assert isinstance(info, dict)
    assert 'title' in info
    assert 'units' in info
    assert 'frequency' in info
    assert 'PCE' in info['title'] or 'pce' in info['title'].lower()


def test_search_series(fred_server):
    """Test searching for series"""
    results = fred_server.search_series('inflation', limit=5)
    
    assert isinstance(results, pd.DataFrame)
    assert len(results) <= 5
    assert 'title' in results.columns


def test_get_multiple_series(fred_server):
    """Test fetching multiple series at once"""
    series_ids = ['UNRATE', 'PCEPILFE', 'GDPC1']
    data = fred_server.get_multiple_series(
        series_ids,
        start_date='2020-01-01'
    )
    
    assert isinstance(data, pd.DataFrame)
    assert len(data.columns) == 3
    for series_id in series_ids:
        assert series_id in data.columns


def test_list_available_tools(fred_server):
    """Test listing available tools"""
    tools = fred_server.list_available_tools()
    
    assert isinstance(tools, list)
    assert len(tools) > 0
    
    # Check tool structure
    for tool in tools:
        assert 'name' in tool
        assert 'description' in tool
        assert 'parameters' in tool


def test_invalid_series_id(fred_server):
    """Test handling of invalid series ID"""
    with pytest.raises(Exception):
        fred_server.get_series('INVALID_SERIES_ID_12345')


def test_get_series_with_frequency(fred_server):
    """Test fetching series with frequency conversion"""
    # Monthly unemployment rate, converted to quarterly
    data = fred_server.get_series(
        'UNRATE',
        start_date='2020-01-01',
        frequency='q'
    )
    
    assert isinstance(data, pd.Series)
    assert len(data) > 0


def test_common_series_constant():
    """Test that COMMON_SERIES dict is properly defined"""
    from servers.fred import COMMON_SERIES
    
    assert isinstance(COMMON_SERIES, dict)
    assert 'PCEPILFE' in COMMON_SERIES
    assert 'UNRATE' in COMMON_SERIES
    assert 'GDPC1' in COMMON_SERIES
    
    # Check descriptions are meaningful
    assert 'PCE' in COMMON_SERIES['PCEPILFE']
    assert 'Unemployment' in COMMON_SERIES['UNRATE']


@pytest.mark.slow
def test_get_release_dates(fred_server):
    """Test getting release dates for a series"""
    dates = fred_server.get_release_dates('PCEPILFE')
    
    assert isinstance(dates, pd.DataFrame)
    assert len(dates) > 0


# Integration test
def test_full_forecast_workflow(fred_server):
    """Test complete forecast workflow"""
    # This is more of an integration test
    from skills.core_pce_forecast.forecast import (
        fetch_data, transform_data
    )
    
    # Fetch data
    raw_data = fetch_data(fred_server, start_date='2020-01-01')
    assert isinstance(raw_data, pd.DataFrame)
    assert len(raw_data) > 0
    
    # Transform data
    transformed = transform_data(raw_data)
    assert isinstance(transformed, pd.DataFrame)
    assert 'inflation_yoy' in transformed.columns
    assert len(transformed) > 0


if __name__ == "__main__":
    # Run tests with: python -m pytest tests/test_fred_server.py -v
    pytest.main([__file__, "-v"])
