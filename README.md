# Zero-Dependency Quantitative Statistical Arbitrage Engine

This repository contains an institutional-grade algorithmic trading pipeline built entirely from scratch in pure Python. It uses zero external mathematical or data science libraries (no `numpy`, no `pandas`, no `scipy`). 

Everything—from live API data ingestion to complex matrix transformations and eigenvalue extraction—is computed natively.

## How It Works

The engine isolates pure alpha from financial markets by applying mathematical abstractions typically used in Quantum Mechanics (solving the Schrödinger Equation).

### 1. The Math Engine (PCA & Covariance)
To find statistical arbitrage opportunities across multiple assets, we must find the **Principal Components** of their price movements.
- The engine calculates an $N \times N$ dense **Covariance Matrix** of asset returns.
- It uses a custom **Householder Transformation** algorithm to crush this dense matrix into a Tridiagonal matrix.
- It applies the **Sturm Sequence** and **Bisection Method** (a technique mathematically guaranteed to find eigenvalues) to extract the Market Risk Factors.

### 2. Eigen-Portfolios (Extracting Alpha)
- The largest eigenvalue represents systemic market risk (the "Market Portfolio"). 
- The second largest eigenvalue represents our pure **Alpha Factor**.
- By extracting the eigenvector associated with this Alpha Factor, the engine generates the exact **Portfolio Weights** (e.g., Long BTC, Short ADA) required to remain mathematically orthogonal to market crashes while maximizing spread volatility.

### 3. Mean-Reversion Execution (Ornstein-Uhlenbeck)
- The spread of this Eigen-portfolio is tracked as a particle in a harmonic oscillator.
- We calculate the Z-Score of the spread over time.
- **Execution Logic**: 
  - When $Z > 2.0$, the spread is mathematically overextended to the upside. The engine signals a **SHORT SPREAD**.
  - When $Z < -2.0$, the spread is mathematically overextended to the downside. The engine signals a **BUY SPREAD**.

## Files in this Repository

- `data_feed.py` & `multi_data_feed.py`: Pure `urllib` scripts that pull historical price data directly from public Binance APIs.
- `core_math.py`: The heart of the linear algebra engine (Sturm sequence, inverse iteration, Householder tridiagonalization).
- `eigen_portfolio.py`: Constructs the Covariance Matrix and extracts the principal components.
- `backtest.py`: Splits data into Train/Test sets, generates optimal weights, and plots the out-of-sample Ornstein-Uhlenbeck Z-score in the terminal using a custom ASCII plotter.
- `live_execution.py`: Pulls live hourly data to generate real-time execution signals and calculate current Z-scores.

## Running the Engine

No `pip install` required. Just run the Python files directly:

```bash
# Run the Out-of-Sample Backtest
python3 backtest.py

# Generate a Live Execution Signal for right now
python3 live_execution.py
```

## Disclaimer
This project is an algorithmic/mathematical exploration of Statistical Arbitrage and Principal Component Analysis. It is not financial advice.
