import urllib.request
import json

def get_binance_klines(symbol, interval="1h", limit=200):
    """
    Fetches historical price data using zero external libraries.
    We tap directly into the Binance API via standard urllib.
    """
    url = f"https://api.binance.com/api/v3/klines?symbol={symbol}&interval={interval}&limit={limit}"
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    
    with urllib.request.urlopen(req) as response:
        data = json.loads(response.read().decode('utf-8'))
    
    # Binance kline format: [Open time, Open, High, Low, Close, Volume, ...]
    # We only extract the closing prices (index 4)
    closes = [float(candle[4]) for candle in data]
    return closes

if __name__ == "__main__":
    print("Fetching BTC prices...")
    btc = get_binance_klines("BTCUSDT", limit=5)
    print(f"Last 5 BTC Hourly Closes: {btc}")
