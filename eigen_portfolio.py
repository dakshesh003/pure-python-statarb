import math
import sys

# We dynamically inject your QM solver into the Python path
# to reuse the EXACT Sturm sequence eigenvalue solver!
sys.path.append('/root/qm_project')
from verify_pure_python import count_eigenvalues_below, find_eigenvalue_bisection, inverse_iteration

def mean(x):
    return sum(x) / len(x)

def build_covariance_matrix(returns_matrix):
    """
    Takes an N x M matrix (N assets, M time steps) and 
    returns the N x N dense covariance matrix.
    """
    N = len(returns_matrix)
    M = len(returns_matrix[0])
    
    means = [mean(returns_matrix[i]) for i in range(N)]
    cov_matrix = [[0.0 for _ in range(N)] for _ in range(N)]
    
    for i in range(N):
        for j in range(N):
            s = sum((returns_matrix[i][k] - means[i]) * (returns_matrix[j][k] - means[j]) for k in range(M))
            cov_matrix[i][j] = s / (M - 1)
            
    return cov_matrix

def householder_tridiagonal(matrix):
    """
    Transforms a dense symmetric matrix into a tridiagonal matrix 
    using Householder reflections. 
    This is required so we can use your QM Sturm sequence!
    """
    n = len(matrix)
    A = [row[:] for row in matrix] # copy
    
    for k in range(n - 2):
        # Extract column below diagonal
        x = [A[i][k] for i in range(k + 1, n)]
        
        # Calculate norm of x
        alpha = math.sqrt(sum(xi**2 for xi in x))
        if x[0] > 0: alpha = -alpha
            
        r = math.sqrt(0.5 * (alpha**2 - x[0]*alpha))
        if r == 0: continue
            
        # Create vector v
        v = [0.0] * (n - k - 1)
        v[0] = (x[0] - alpha) / (2 * r)
        for i in range(1, len(x)):
            v[i] = x[i] / (2 * r)
            
        # Apply transformation: A = A - 2 * v * (v^T * A) - 2 * (A * v) * v^T + 4 * v * (v^T * A * v) * v^T
        # We do this efficiently by computing p = 2 * A * v and w = p - (v^T * p) * v
        # Then A = A - v * w^T - w * v^T
        p = [0.0] * (n - k - 1)
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                p[i - k - 1] += 2 * A[i][j] * v[j - k - 1]
                
        vTp = sum(v[i] * p[i] for i in range(n - k - 1))
        
        w = [p[i] - vTp * v[i] for i in range(n - k - 1)]
        
        # Update submatrix
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                A[i][j] -= (v[i - k - 1] * w[j - k - 1] + w[i - k - 1] * v[j - k - 1])
                A[j][i] = A[i][j]
                
        # Update k-th row and column
        A[k][k+1] = alpha
        A[k+1][k] = alpha
        for i in range(k + 2, n):
            A[k][i] = 0.0
            A[i][k] = 0.0
            
    # Extract diagonals
    main_diag = [A[i][i] for i in range(n)]
    off_diag = [A[i][i+1] for i in range(n-1)]
    
    return main_diag, off_diag

if __name__ == "__main__":
    from multi_data_feed import get_multi_asset_returns
    
    print("\n[1] PULLING MARKET DATA FOR N-ASSETS")
    symbols = ["BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT", "XRPUSDT", "ADAUSDT", "DOGEUSDT"]
    # Get 300 days of returns
    syms, returns = get_multi_asset_returns(symbols, interval="1d", limit=300)
    
    print("\n[2] BUILDING DENSE COVARIANCE MATRIX")
    cov_matrix = build_covariance_matrix(returns)
    print(f"Constructed {len(syms)}x{len(syms)} Covariance Matrix.")
    
    print("\n[3] HOUSEHOLDER TRIDIAGONALIZATION")
    diag, off_diag = householder_tridiagonal(cov_matrix)
    print("Matrix successfully crushed into Tridiagonal form!")
    
    print("\n[4] RUNNING QUANTUM STURM SEQUENCE (Finding Market Risk Factors)")
    # Calculate Gershgorin bounds for the eigenvalues
    E_min = min(diag[i] - (abs(off_diag[i-1]) if i>0 else 0) - (abs(off_diag[i]) if i<len(off_diag) else 0) for i in range(len(diag)))
    E_max = max(diag[i] + (abs(off_diag[i-1]) if i>0 else 0) + (abs(off_diag[i]) if i<len(off_diag) else 0) for i in range(len(diag)))
    
    # We want the LARGEST eigenvalue (the market). 
    # The Sturm sequence bisection finds the n-th eigenvalue from the bottom.
    # So we look for n = N-1 (the largest one)
    N = len(diag)
    market_eigenvalue = find_eigenvalue_bisection(diag, off_diag, N-1, E_min - 0.1, E_max + 0.1)
    
    print(f"\n=> 🌊 LARGEST EIGENVALUE (Market Risk Factor): {market_eigenvalue:.8f}")
    
    # Let's find the second largest (the highest alpha component)
    alpha_eigenvalue = find_eigenvalue_bisection(diag, off_diag, N-2, E_min - 0.1, E_max + 0.1)
    print(f"=> 🎯 2nd LARGEST EIGENVALUE (Primary Alpha Factor): {alpha_eigenvalue:.8f}")
    
    print("\n[CONCLUSION]")
    print("We just used the exact same Quantum Mechanics code that simulated")
    print("electrons in a double-well to isolate systemic market risk across 7 crypto assets.")
