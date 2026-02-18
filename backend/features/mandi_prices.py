# backend/features/mandi_prices.py

import pandas as pd
from datetime import datetime
from backend import config

def get_zambian_market_prices(province: str = "All", commodity: str = "All"):
    """
    Get market prices for Zambian crops
    Data source: backend/data/zambian_markets.csv
    """
    try:
        # Read Zambian market data
        df = pd.read_csv('backend/data/zambian_markets.csv')

        # Filter by province if specified
        if province != "All":
            df = df[df['Province'].str.lower() == province.lower()]

        # Filter by commodity if specified
        if commodity != "All":
            df = df[df['Crop'].str.lower() == commodity.lower()]

        if df.empty:
            return {
                "status": "error",
                "error": f"No prices found for {commodity} in {province}",
                "data": [],
                "count": 0
            }

        # Sort by price (highest first)
        df = df.sort_values('Price_per_kg_ZMW', ascending=False)

        # Convert to dictionary
        prices = df.to_dict(orient='records')

        # Create summary
        if len(prices) > 0:
            best_price = prices[0]
            summary = (
                f"📈 Best rate for {commodity.title()} "
                f"{'in ' + province if province != 'All' else 'nationwide'} "
                f"is K{best_price['Price_per_kg_ZMW']:.2f}/kg at {best_price['Market']}."
            )
        else:
            summary = f"No price data available for {commodity} in {province}"

        return {
            "status": "success",
            "query": {
                "province": province,
                "commodity": commodity,
                "source": "Zambian Markets Data"
            },
            "summary": summary,
            "currency": "ZMW (Kwacha)",
            "currency_symbol": config.CURRENCY_SYMBOL,
            "data": prices,
            "count": len(prices),
            "last_updated": datetime.now().strftime("%Y-%m-%d")
        }

    except FileNotFoundError:
        # Fallback mock data if CSV doesn't exist
        return {
            "status": "success",
            "query": {
                "province": province,
                "commodity": commodity,
                "source": "Sample Data"
            },
            "summary": "Sample data - CSV file not found",
            "currency": "ZMW (Kwacha)",
            "currency_symbol": "K",
            "data": [
                {"Crop": "Maize", "Market": "Soweto Market", "Province": "Lusaka", "Price_per_kg_ZMW": 8.50},
                {"Crop": "Tobacco", "Market": "Chipata Market", "Province": "Eastern", "Price_per_kg_ZMW": 45.00},
                {"Crop": "Cotton", "Market": "Monze Market", "Province": "Southern", "Price_per_kg_ZMW": 12.50}
            ],
            "count": 3,
            "last_updated": datetime.now().strftime("%Y-%m-%d")
        }
    except Exception as e:
        return {
            "status": "error",
            "error": str(e),
            "data": [],
            "count": 0
        }

# Legacy function for compatibility (redirects to new Zambian function)
def get_live_prices_for_commodity(state: str = "Lusaka", commodity: str = "Maize"):
    """Legacy function redirecting to Zambian prices"""
    return get_zambian_market_prices(province=state, commodity=commodity)

