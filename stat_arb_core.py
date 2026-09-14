# stat_arb_core.py
# Pure Python Statistical Arbitrage Engine

def mean(data):
    return sum(data) / len(data)

def variance(data):
    mu = mean(data)
    return sum((x - mu) ** 2 for x in data) / (len(data) - 1)

def covariance(x, y):
    if len(x) != len(y):
        raise ValueError("Arrays must be same length")
    mu_x = mean(x)
    mu_y = mean(y)
    return sum((x[i] - mu_x) * (y[i] - mu_y) for i in range(len(x))) / (len(x) - 1)

def linear_regression(x, y):
    """
    Calculates Beta (Hedge Ratio) and Alpha.
    y = Beta * x + Alpha
    This finds the 'ground state' relationship between two assets.
    """
    beta = covariance(x, y) / variance(x)
    alpha = mean(y) - beta * mean(x)
    return beta, alpha

def calculate_spread(asset_x, asset_y, beta):
    """
    Spread = Asset Y - (Beta * Asset X)
    This is our 'particle in a potential well'. We want it to mean-revert.
    """
    return [asset_y[i] - (beta * asset_x[i]) for i in range(len(asset_x))]

def calculate_zscore(spread):
    """
    Normalizes the spread. 
    Z > 2 implies short the spread (sell Y, buy X).
    Z < -2 implies buy the spread (buy Y, sell X).
    """
    mu = mean(spread)
    var = variance(spread)
    std_dev = var ** 0.5
    return [(s - mu) / std_dev for s in spread]

if __name__ == "__main__":
    from data_feed import get_binance_klines
    
    print("--- INGESTING MARKET DATA ---")
    # Fetching 200 hours of Bitcoin and Ethereum prices
    btc = get_binance_klines("BTCUSDT", interval="1h", limit=200)
    eth = get_binance_klines("ETHUSDT", interval="1h", limit=200)
    
    print("--- CALCULATING STATISTICAL ARBITRAGE PARAMETERS ---")
    # ETH is Y, BTC is X. We find how much ETH moves for every $1 move in BTC.
    beta, alpha = linear_regression(btc, eth)
    print(f"Hedge Ratio (Beta): {beta:.5f}")
    
    # Calculate the spread over time
    spread = calculate_spread(btc, eth, beta)
    zscores = calculate_zscore(spread)
    
    current_z = zscores[-1]
    print(f"Current Spread Z-Score: {current_z:.2f}")
    
    print("\n--- TRADING SIGNAL ---")
    if current_z > 2.0:
        print("🚨 SIGNAL: SELL THE SPREAD")
        print(f"Action: Short 1 unit of ETH, Long {beta:.3f} units of BTC")
    elif current_z < -2.0:
        print("🚨 SIGNAL: BUY THE SPREAD")
        print(f"Action: Long 1 unit of ETH, Short {beta:.3f} units of BTC")
    else:
        print("💤 SIGNAL: HOLD")
        print("The spread is resting near the bottom of the potential well. No arbitrage available.")
