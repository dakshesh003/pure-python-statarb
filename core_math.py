import math

def count_eigenvalues_below(diag, off_diag, mu):
    N = len(diag)
    count = 0
    d = diag[0] - mu
    if d == 0.0: d = 1e-300
    if d < 0: count += 1
    for k in range(1, N):
        d = (diag[k] - mu) - (off_diag[k-1]**2) / d
        if d == 0.0: d = 1e-300
        if d < 0: count += 1
    return count

def find_eigenvalue_bisection(diag, off_diag, n, E_lo, E_hi, tol=1e-12):
    for _ in range(200):
        E_mid = (E_lo + E_hi) / 2.0
        if (E_hi - E_lo) < tol or E_mid == E_lo or E_mid == E_hi:
            break
        count = count_eigenvalues_below(diag, off_diag, E_mid)
        if count <= n:
            E_lo = E_mid
        else:
            E_hi = E_mid
    return (E_lo + E_hi) / 2.0

def tridiagonal_solve_pivoting(main_diag, off_diag, rhs):
    n = len(main_diag)
    md = list(main_diag)
    ud = list(off_diag) + [0.0]
    uud = [0.0] * n
    ld = list(off_diag) + [0.0]
    b = list(rhs)
    
    for i in range(n - 1):
        if abs(ld[i]) > abs(md[i]):
            md[i], ld[i] = ld[i], md[i]
            ud[i], md[i+1] = md[i+1], ud[i]
            uud[i], ud[i+1] = ud[i+1], uud[i]
            b[i], b[i+1] = b[i+1], b[i]
        if md[i] == 0.0: continue
        factor = ld[i] / md[i]
        md[i+1] -= factor * ud[i]
        ud[i+1] -= factor * uud[i]
        b[i+1] -= factor * b[i]
        
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        val = b[i]
        if i + 1 < n: val -= ud[i] * x[i+1]
        if i + 2 < n: val -= uud[i] * x[i+2]
        if md[i] != 0.0: x[i] = val / md[i]
    return x

def inverse_iteration(diag, off_diag, eigenvalue, prev_eigs, dx=1.0, tol=1e-10):
    n = len(diag)
    shift = 1e-10
    shifted_diag = [d - eigenvalue - shift for d in diag]
    x = [1.0] * n
    
    def orthogonalize(vec):
        for v in prev_eigs:
            dot = sum(vec[i]*v[i]*dx for i in range(n))
            vec = [vec[i] - dot*v[i] for i in range(n)]
        return vec
        
    x = orthogonalize(x)
    norm = math.sqrt(sum(xi*xi for xi in x) * dx)
    if norm > 0: x = [xi/norm for xi in x]
    
    for _ in range(100):
        x_new = tridiagonal_solve_pivoting(shifted_diag, off_diag, x)
        x_new = orthogonalize(x_new)
        norm = math.sqrt(sum(xi*xi for xi in x_new) * dx)
        if norm == 0: break
        x_new = [xi/norm for xi in x_new]
        diff1 = sum((x_new[i] - x[i])**2 for i in range(n))
        diff2 = sum((x_new[i] + x[i])**2 for i in range(n))
        if min(diff1, diff2) < tol:
            x = x_new
            break
        x = x_new
    return x

def ascii_plot(x, y, width=60, height=14, title="", zero_line=False):
    if not y: return
    y_min, y_max = min(y), max(y)
    if abs(y_max - y_min) < 1e-15: y_max = y_min + 1
    pad = (y_max - y_min) * 0.05
    y_min -= pad; y_max += pad
    y_range = y_max - y_min
    x_min, x_max = min(x), max(x)
    x_range = x_max - x_min

    canvas = [[' '] * width for _ in range(height)]
    if zero_line and y_min < 0 < y_max:
        zr = int((1 - (0 - y_min) / y_range) * (height - 1))
        if 0 <= zr < height:
            for c in range(width): canvas[zr][c] = '-'

    for xi, yi in zip(x, y):
        col = int((xi - x_min) / x_range * (width - 1))
        row = int((1 - (yi - y_min) / y_range) * (height - 1))
        col = max(0, min(width - 1, col))
        row = max(0, min(height - 1, row))
        canvas[row][col] = '*'

    print(f"\n  {title}")
    print(f"  {'=' * (width + 2)}")
    for ri, row in enumerate(canvas):
        lb = f"{y_max:>9.4f}" if ri == 0 else (f"{y_min:>9.4f}" if ri == height - 1 else "         ")
        print(f"{lb} |{''.join(row)}|")
    print(f"          {'=' * (width + 2)}")
    print(f"          {x_min:<9.3f}{' ' * (width - 18)}{x_max:>9.3f}")
