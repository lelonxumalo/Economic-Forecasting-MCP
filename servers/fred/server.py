"""
FRED MCP Server

Exposes Federal Reserve Economic Data (FRED) as MCP tools.
Each tool becomes a callable function in the code execution environment.
"""

import os
from typing import Optional, List, Dict, Any
from datetime import datetime
from fredapi import Fred
from dotenv import load_dotenv
import pandas as pd

load_dotenv()


class FREDServer:
    """MCP Server for Federal Reserve Economic Data"""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize FRED server
        
        Args:
            api_key: FRED API key (or set FRED_API_KEY env var)
        """
        self.api_key = api_key or os.getenv("FRED_API_KEY")
        if not self.api_key:
            raise ValueError("FRED_API_KEY not found in environment variables")
        
        self.fred = Fred(api_key=self.api_key)
        self.name = "fred"
        
    def get_series(
        self, 
        series_id: str, 
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        frequency: Optional[str] = None
    ) -> pd.Series:
        """
        Retrieve a data series from FRED
        
        Args:
            series_id: FRED series identifier (e.g., 'PCEPILFE' for Core PCE)
            start_date: Start date in 'YYYY-MM-DD' format (optional)
            end_date: End date in 'YYYY-MM-DD' format (optional)
            frequency: Data frequency - 'd', 'w', 'm', 'q', 'a' (optional)
            
        Returns:
            pandas Series with the data
            
        Examples:
            >>> server.get_series('PCEPILFE', start_date='2020-01-01')
            >>> server.get_series('UNRATE', frequency='m')
        """
        observation_start = start_date if start_date else '1900-01-01'
        observation_end = end_date if end_date else datetime.today().strftime('%Y-%m-%d')
        
        # Only pass frequency if specified (FRED doesn't like None)
        kwargs = {
            'observation_start': observation_start,
            'observation_end': observation_end
        }
        if frequency is not None:
            kwargs['frequency'] = frequency
        
        data = self.fred.get_series(series_id, **kwargs)
        
        return data
    
    def get_series_info(self, series_id: str) -> Dict[str, Any]:
        """
        Get metadata about a FRED series
        
        Args:
            series_id: FRED series identifier
            
        Returns:
            Dictionary with series metadata (title, units, frequency, etc.)
        """
        info = self.fred.get_series_info(series_id)
        return info.to_dict()
    
    def search_series(self, search_text: str, limit: int = 10) -> pd.DataFrame:
        """
        Search FRED for series matching text
        
        Args:
            search_text: Text to search for
            limit: Maximum number of results to return
            
        Returns:
            DataFrame with matching series information
        """
        results = self.fred.search(search_text, limit=limit)
        return results
    
    def get_multiple_series(
        self,
        series_ids: List[str],
        start_date: Optional[str] = None,
        end_date: Optional[str] = None
    ) -> pd.DataFrame:
        """
        Retrieve multiple series and combine into a DataFrame
        
        Args:
            series_ids: List of FRED series identifiers
            start_date: Start date in 'YYYY-MM-DD' format (optional)
            end_date: End date in 'YYYY-MM-DD' format (optional)
            
        Returns:
            DataFrame with all series as columns
        """
        data = {}
        for series_id in series_ids:
            data[series_id] = self.get_series(series_id, start_date, end_date)
        
        return pd.DataFrame(data)
    
    def get_release_dates(self, series_id: str) -> pd.DataFrame:
        """
        Get release dates for a series (useful for real-time data analysis)
        
        Args:
            series_id: FRED series identifier
            
        Returns:
            DataFrame with release dates
        """
        dates = self.fred.get_series_all_releases(series_id)
        return dates
    
    def list_available_tools(self) -> List[Dict[str, str]]:
        """
        List all available tools this server provides
        
        Returns:
            List of tool definitions with name and description
        """
        return [
            {
                "name": "get_series",
                "description": "Retrieve a data series from FRED",
                "parameters": ["series_id", "start_date", "end_date", "frequency"]
            },
            {
                "name": "get_series_info", 
                "description": "Get metadata about a FRED series",
                "parameters": ["series_id"]
            },
            {
                "name": "search_series",
                "description": "Search FRED for series matching text",
                "parameters": ["search_text", "limit"]
            },
            {
                "name": "get_multiple_series",
                "description": "Retrieve multiple series and combine into DataFrame",
                "parameters": ["series_ids", "start_date", "end_date"]
            },
            {
                "name": "get_release_dates",
                "description": "Get release dates for a series",
                "parameters": ["series_id"]
            }
        ]


# Common FRED series for quick reference
COMMON_SERIES = {
    # Inflation
    "PCEPILFE": "Core PCE Price Index",
    "CPIAUCSL": "CPI All Urban Consumers",
    "CPILFESL": "Core CPI",
    
    # Labor Market
    "UNRATE": "Unemployment Rate",
    "PAYEMS": "Nonfarm Payrolls",
    "CIVPART": "Labor Force Participation Rate",
    "AHETPI": "Average Hourly Earnings",
    
    # GDP and Output
    "GDPC1": "Real GDP",
    "GDPPOT": "Real Potential GDP",
    "INDPRO": "Industrial Production Index",
    
    # Financial
    "DFF": "Federal Funds Rate",
    "DGS10": "10-Year Treasury Rate",
    "DEXUSEU": "USD/EUR Exchange Rate",
    
    # Housing
    "HOUST": "Housing Starts",
    "CSUSHPISA": "Case-Shiller Home Price Index",
}


if __name__ == "__main__":
    # Test the server
    server = FREDServer()
    
    # Test fetching Core PCE
    print("Testing FRED server...")
    core_pce = server.get_series("PCEPILFE", start_date="2020-01-01")
    print(f"\nCore PCE data (last 5 observations):")
    print(core_pce.tail())
    
    # Test series info
    info = server.get_series_info("PCEPILFE")
    print(f"\nCore PCE Info:")
    print(f"Title: {info['title']}")
    print(f"Units: {info['units']}")
    print(f"Frequency: {info['frequency']}")
    
    # Test available tools
    print("\nAvailable tools:")
    for tool in server.list_available_tools():
        print(f"  - {tool['name']}: {tool['description']}")
