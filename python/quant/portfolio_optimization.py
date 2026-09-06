"""
Portfolio Optimization: Classical (Markowitz mean-variance) vs. Quantum-inspired (QAOA).

This is the flagship "classical vs. quantum" comparison module.
"""
import numpy as np
from scipy.optimize import minimize


def classical_min_variance(mean_returns: np.ndarray, cov_matrix: np.ndarray, target_return: float | None = None):
    """
    Classical Markowitz mean-variance optimization.
    Finds portfolio weights that minimize variance, subject to:
      - weights sum to 1
      - (optionally) portfolio expected return == target_return
      - no short-selling (weights >= 0)

    Returns dict with weights, expected_return, volatility.
    """
    n = len(mean_returns)
    x0 = np.repeat(1 / n, n)
    bounds = tuple((0.0, 1.0) for _ in range(n))

    constraints = [{"type": "eq", "fun": lambda w: np.sum(w) - 1}]
    if target_return is not None:
        constraints.append({"type": "eq", "fun": lambda w: w @ mean_returns - target_return})

    def portfolio_variance(w):
        return w @ cov_matrix @ w

    result = minimize(portfolio_variance, x0, method="SLSQP", bounds=bounds, constraints=constraints)
    weights = result.x
    exp_ret = weights @ mean_returns
    vol = np.sqrt(weights @ cov_matrix @ weights)
    return {"weights": weights, "expected_return": exp_ret, "volatility": vol, "success": result.success}


def efficient_frontier(mean_returns: np.ndarray, cov_matrix: np.ndarray, n_points: int = 25):
    """Trace out the classical efficient frontier across a range of target returns."""
    lo, hi = mean_returns.min(), mean_returns.max()
    targets = np.linspace(lo, hi, n_points)
    frontier = []
    for t in targets:
        res = classical_min_variance(mean_returns, cov_matrix, target_return=t)
        if res["success"]:
            frontier.append(res)
    return frontier


def quantum_portfolio_optimize(mean_returns: np.ndarray, cov_matrix: np.ndarray, risk_aversion: float = 0.5,
                                budget: int | None = None, reps: int = 2):
    """
    Quantum-inspired portfolio optimization via QAOA (Qiskit).

    This frames portfolio selection as a QUBO (Quadratic Unconstrained Binary
    Optimization) problem: each asset is either included (1) or not (0) in the
    portfolio, and QAOA searches for the bit-string that minimizes
        risk_aversion * variance - expected_return
    subject to (softly) selecting `budget` assets.

    Requires `qiskit` and `qiskit-optimization` to be installed
    (pip install qiskit qiskit-optimization qiskit-algorithms).
    Falls back with an informative error if not installed -- this module is
    meant to be filled in together as the next build step.
    """
    try:
        from qiskit_optimization import QuadraticProgram
        from qiskit_optimization.algorithms import MinimumEigenOptimizer
        from qiskit_algorithms import QAOA
        from qiskit_algorithms.optimizers import COBYLA
        from qiskit.primitives import Sampler
    except ImportError as e:
        raise ImportError(
            "Quantum optimization requires qiskit + qiskit-optimization + qiskit-algorithms. "
            "Install with: pip install qiskit qiskit-optimization qiskit-algorithms\n"
            "This is the next module to build together -- see README for the IBM Quantum setup."
        ) from e

    n = len(mean_returns)
    budget = budget or n // 2

    qp = QuadraticProgram()
    for i in range(n):
        qp.binary_var(name=f"x{i}")

    # Objective: minimize risk_aversion * w^T Sigma w - mu^T w  (a standard QUBO framing)
    linear = {f"x{i}": -mean_returns[i] for i in range(n)}
    quadratic = {(f"x{i}", f"x{j}"): risk_aversion * cov_matrix[i, j] for i in range(n) for j in range(n)}
    qp.minimize(linear=linear, quadratic=quadratic)
    qp.linear_constraint(linear={f"x{i}": 1 for i in range(n)}, sense="==", rhs=budget, name="budget")

    qaoa = QAOA(sampler=Sampler(), optimizer=COBYLA(), reps=reps)
    optimizer = MinimumEigenOptimizer(qaoa)
    result = optimizer.solve(qp)

    selected = [i for i, v in enumerate(result.x) if v > 0.5]
    return {"selected_assets": selected, "objective_value": result.fval, "raw_result": result}


def kelly_criterion(expected_return: float, risk_free_rate: float, variance: float) -> float:
    """
    Kelly Criterion (continuous/investment form): the fraction of
    capital to allocate to a risky asset that maximizes long-run
    geometric growth. f* = (mu - r) / sigma^2. Can exceed 1.0 (implying
    leverage) or go negative (implying a short position) -- the raw
    optimum, not a constrained real-world recommendation.
    """
    return (expected_return - risk_free_rate) / variance


def black_litterman(cov_matrix: np.ndarray, market_weights: np.ndarray, risk_aversion: float,
                     tau: float, p: np.ndarray, q: np.ndarray, omega: np.ndarray | None = None) -> dict:
    """
    Black-Litterman model: blends market-implied equilibrium returns
    with an investor's own views into a posterior expected-return
    vector, avoiding the extreme, unstable weights that feeding noisy
    historical return estimates directly into mean-variance
    optimization tends to produce.

    market_weights: N-vector of market-cap weights (the "consensus"
    portfolio the equilibrium returns are implied from).
    p: KxN "picking matrix" -- which assets each of K views involves,
    e.g. [[1, -1, 0]] for a single view that asset 0 outperforms asset 1.
    q: K-vector of the view's return values.
    omega: KxK view-uncertainty matrix; defaults to the standard
    tau * P @ Sigma @ P' convention (diagonalized) when not specified,
    since that's what a person without their own confidence estimate
    for each view would normally use.
    """
    pi = risk_aversion * cov_matrix @ market_weights

    if omega is None:
        omega = np.diag(np.diag(tau * p @ cov_matrix @ p.T))

    tau_sigma_inv = np.linalg.inv(tau * cov_matrix)
    omega_inv = np.linalg.inv(omega)

    posterior_cov_inv = tau_sigma_inv + p.T @ omega_inv @ p
    posterior_mean = np.linalg.solve(posterior_cov_inv, tau_sigma_inv @ pi + p.T @ omega_inv @ q)

    return {"implied_equilibrium_returns": pi, "posterior_expected_returns": posterior_mean}


if __name__ == "__main__":
    # Mock data for a quick sanity check (replace with real market data via python/data/market_data.py)
    np.random.seed(42)
    mean_returns = np.array([0.08, 0.12, 0.10, 0.15])
    vols = np.array([0.15, 0.25, 0.18, 0.30])
    corr = np.array([
        [1.0, 0.3, 0.2, 0.1],
        [0.3, 1.0, 0.4, 0.2],
        [0.2, 0.4, 1.0, 0.3],
        [0.1, 0.2, 0.3, 1.0],
    ])
    cov_matrix = np.outer(vols, vols) * corr

    result = classical_min_variance(mean_returns, cov_matrix)
    print("Classical min-variance weights:", np.round(result["weights"], 4))
    print("Expected return:", round(result["expected_return"], 4))
    print("Volatility:", round(result["volatility"], 4))
