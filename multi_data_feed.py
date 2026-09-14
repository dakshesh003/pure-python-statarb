import urllib.request
import json
import time

def get_binance_klines(symbol, interval="1d", limit=100):
    url = f"https://api.binance.com/api/v3/klines?symbol={symbol}&interval={interval}&limit={limit}"
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    try:
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode('utf-8'))
        return [float(candle[4]) for candle in data]
    except Exception as e:
        print(f"Error fetching {symbol}: {e}")
        return []

def get_multi_asset_returns(symbols, interval="1d", limit=100):
    """
    Fetches data for multiple assets and calculates their daily returns.
    Returns an N x M matrix (N assets, M time periods).
    """
    print(f"Fetching data for {len(symbols)} assets...")
    price_matrix = []
    valid_symbols = []
    
    for sym in symbols:
        prices = get_binance_klines(sym, interval, limit)
        time.sleep(0.1) # Be polite to the API
        
        if len(prices) == limit:
            # Calculate returns: (P_t - P_{t-1}) / P_{t-1}
            returns = [(prices[i] - prices[i-1])/prices[i-1] for i in range(1, len(prices))]
            price_matrix.append(returns)
            valid_symbols.append(sym)
        else:
            print(f"Skipping {sym}, insufficient data.")
            
    return valid_symbols, price_matrix

if __name__ == "__main__":
    symbols = ["BTCUSDT", "ETHUSDT", "SOLUSDT", "XRPUSDT", "ADAUSDT"]
    syms, returns = get_multi_asset_returns(symbols, limit=10)
    print(f"\nSuccessfully fetched {len(syms)} assets.")
    print(f"Returns matrix shape: {len(returns)} assets x {len(returns[0])} time steps")
