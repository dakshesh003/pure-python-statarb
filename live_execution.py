import math

from multi_data_feed import get_multi_asset_returns
from backtest import build_covariance_matrix, power_iteration, deflate_matrix, mean, dot

def get_live_signal():
    symbols = ["BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT", "XRPUSDT", "ADAUSDT"]
    # We use 1-hour candles to get a tight, actionable trading signal for right now.
    syms, all_returns = get_multi_asset_returns(symbols, interval="1h", limit=500)
    
    if not all_returns or not all_returns[0]:
        print("Error fetching data.")
        return
        
    # Train on the first 400 hours to lock in the stable Eigen-portfolio
    train_returns = [r[:400] for r in all_returns]
    # Test on the last 100 hours to establish the current volatility well
    recent_returns = [r[400:] for r in all_returns] 
    
    cov_matrix = build_covariance_matrix(train_returns)
    eigval_1, eigvec_1 = power_iteration(cov_matrix)
    deflated_cov = deflate_matrix(cov_matrix, eigval_1, eigvec_1)
    eigval_2, alpha_weights = power_iteration(deflated_cov)
    
    M_recent = len(recent_returns[0])
    recent_spread = [0.0] * M_recent
    portfolio_returns = [0.0] * M_recent
    
    for t in range(M_recent):
        portfolio_returns[t] = sum(alpha_weights[i] * recent_returns[i][t] for i in range(len(syms)))
        if t == 0:
            recent_spread[t] = portfolio_returns[t]
        else:
            recent_spread[t] = recent_spread[t-1] + portfolio_returns[t]
            
    mu_s = mean(recent_spread)
    var_s = sum((x - mu_s)**2 for x in recent_spread) / (M_recent - 1)
    std_s = math.sqrt(var_s)
    
    current_spread_value = recent_spread[-1]
    current_z = (current_spread_value - mu_s) / std_s
    
    print("\n" + "="*55)
    print(" 🔴 LIVE QUANTITATIVE STAT-ARB ENGINE (PAPER TRADING)")
    print("="*55)
    print(f"Timeframe: 1-Hour Candles | Target: {len(syms)} Assets")
    print(f"CURRENT SPREAD Z-SCORE: {current_z:+.3f}")
    print("-" * 55)
    
    print("OPTIMAL EIGEN-PORTFOLIO WEIGHTS:")
    for i, sym in enumerate(syms):
        direction = "LONG " if alpha_weights[i] > 0 else "SHORT"
        print(f"  {sym[:4]:<4} : {alpha_weights[i]:>+8.4f}  ({direction})")
    
    print("-" * 55)
    print("PREDICTION & EXECUTION:")
    
    if current_z > 2.0:
        print("🚨 SIGNAL: STRONG SHORT SPREAD")
        print("PREDICTION: Spread is mathematically overextended to the UPSIDE.")
        print("ACTION: Execute INVERSE of the portfolio weights to capture reversion.")
        for i, sym in enumerate(syms):
            action = "SELL" if alpha_weights[i] > 0 else "BUY "
            print(f" -> {action} {abs(alpha_weights[i]):.4f} units of {sym[:4]}")
    elif current_z < -2.0:
        print("🚨 SIGNAL: STRONG BUY SPREAD")
        print("PREDICTION: Spread is mathematically overextended to the DOWNSIDE.")
        print("ACTION: Execute EXACT portfolio weights to capture reversion.")
        for i, sym in enumerate(syms):
            action = "BUY " if alpha_weights[i] > 0 else "SELL"
            print(f" -> {action} {abs(alpha_weights[i]):.4f} units of {sym[:4]}")
    else:
        print("💤 SIGNAL: NEUTRAL (WAITING STATE)")
        direction = "DOWN" if current_z > 0 else "UP"
        print(f"PREDICTION: The spread is currently predicted to drift {direction}")
        print("            towards the mean (0.0).")
        print("ACTION: HOLD. The 'particle' is too close to the bottom of the")
        print("        potential well. There is not enough potential energy")
        print("        to guarantee a profitable snap-back.")
        print(f"Distance to trigger threshold: {2.0 - abs(current_z):.3f} Z-units.")
        print("=" * 55)
        
if __name__ == "__main__":
    get_live_signal()
