import math
from core_math import ascii_plot

def mean(x): return sum(x) / len(x)
def dot(v1, v2): return sum(x*y for x, y in zip(v1, v2))
def normalize(v):
    mag = math.sqrt(sum(x*x for x in v))
    return [x/mag for x in v] if mag > 0 else v

def build_covariance_matrix(returns_matrix):
    N, M = len(returns_matrix), len(returns_matrix[0])
    means = [mean(returns_matrix[i]) for i in range(N)]
    cov = [[0.0]*N for _ in range(N)]
    for i in range(N):
        for j in range(N):
            cov[i][j] = sum((returns_matrix[i][k] - means[i]) * (returns_matrix[j][k] - means[j]) for k in range(M)) / (M - 1)
    return cov

def power_iteration(A, iterations=100):
    """Finds the dominant eigenvalue and eigenvector of a dense matrix."""
    N = len(A)
    v = [1.0] * N
    v = normalize(v)
    for _ in range(iterations):
        # Av = A * v
        Av = [sum(A[i][j] * v[j] for j in range(N)) for i in range(N)]
        v = normalize(Av)
    eigenvalue = dot(v, [sum(A[i][j] * v[j] for j in range(N)) for i in range(N)])
    return eigenvalue, v

def deflate_matrix(A, eigenvalue, eigenvector):
    """Removes the dominant component so we can find the next one."""
    N = len(A)
    A_new = [[0.0]*N for _ in range(N)]
    for i in range(N):
        for j in range(N):
            A_new[i][j] = A[i][j] - eigenvalue * eigenvector[i] * eigenvector[j]
    return A_new

if __name__ == "__main__":
    from multi_data_feed import get_multi_asset_returns
    
    print("\n--- INGESTING PUBLIC MARKET DATA ---")
    symbols = ["BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT", "XRPUSDT", "ADAUSDT"]
    syms, all_returns = get_multi_asset_returns(symbols, interval="1d", limit=200)
    
    # Split into Train (first 100 days) and Test (last 100 days)
    train_returns = [r[:100] for r in all_returns]
    test_returns  = [r[100:] for r in all_returns]
    
    print("\n--- CALCULATING EIGEN-PORTFOLIOS (TRAINING DATA) ---")
    cov_matrix = build_covariance_matrix(train_returns)
    
    # 1st Eigenvector: The Market
    eigval_1, eigvec_1 = power_iteration(cov_matrix)
    
    # 2nd Eigenvector: The Alpha (StatArb Portfolio)
    deflated_cov = deflate_matrix(cov_matrix, eigval_1, eigvec_1)
    eigval_2, alpha_weights = power_iteration(deflated_cov)
    
    print(f"Market Eigenvalue: {eigval_1:.6f}")
    print(f"Alpha  Eigenvalue: {eigval_2:.6f}")
    
    print("\n--- STAT-ARB PORTFOLIO WEIGHTS ---")
    for i, sym in enumerate(syms):
        print(f"{sym[:4]:<4} : {alpha_weights[i]:>8.4f}")
        
    print("\n--- OUT-OF-SAMPLE BACKTEST (LAST 100 DAYS) ---")
    # Calculate the portfolio value over the test period
    M_test = len(test_returns[0])
    portfolio_returns = [0.0] * M_test
    
    for t in range(M_test):
        # Portfolio return at time t is dot product of weights and asset returns
        r_t = sum(alpha_weights[i] * test_returns[i][t] for i in range(len(syms)))
        portfolio_returns[t] = r_t
        
    # Cumulative sum to simulate portfolio price path (the spread)
    spread = [0.0] * M_test
    for t in range(1, M_test):
        spread[t] = spread[t-1] + portfolio_returns[t]
        
    # Calculate Z-Scores
    mu_s = mean(spread)
    var_s = sum((x - mu_s)**2 for x in spread) / (M_test - 1)
    std_s = math.sqrt(var_s)
    z_scores = [(s - mu_s) / std_s for s in spread]
    
    # Plot using your exact Quantum Mechanics ASCII plotter!
    days = list(range(M_test))
    ascii_plot(days, z_scores, width=60, height=12, title="StatArb Spread Z-Score (Out-of-Sample)", zero_line=True)
