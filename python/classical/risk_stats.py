"""
Risk, return, and portfolio statistics formulas.
Direct port of Finance_Formulas_Reference.xlsx, 'Risk & Portfolio Stats' tab.
"""
import math


def expected_return(returns: list[float], probabilities: list[float]) -> float:
    """Expected return from a discrete probability distribution of scenarios."""
    return sum(r * p for r, p in zip(returns, probabilities))


def variance(returns: list[float], probabilities: list[float], er: float | None = None) -> float:
    """Variance of returns under a discrete probability distribution."""
    if er is None:
        er = expected_return(returns, probabilities)
    return sum(p * (r - er) ** 2 for r, p in zip(returns, probabilities))


def std_dev(returns: list[float], probabilities: list[float]) -> float:
    """Standard deviation = sqrt(variance)."""
    return math.sqrt(variance(returns, probabilities))


def covariance(rho: float, sigma_a: float, sigma_b: float) -> float:
    """Covariance = correlation * sigmaA * sigmaB"""
    return rho * sigma_a * sigma_b


def portfolio_return(weights: list[float], returns: list[float]) -> float:
    """Portfolio expected return = sum(w_i * ER_i)"""
    return sum(w * r for w, r in zip(weights, returns))


def portfolio_variance_two_asset(w_a: float, sigma_a: float, w_b: float, sigma_b: float, cov_ab: float) -> float:
    """Two-asset portfolio variance = wA^2*sA^2 + wB^2*sB^2 + 2*wA*wB*Cov(A,B)"""
    return (w_a ** 2 * sigma_a ** 2) + (w_b ** 2 * sigma_b ** 2) + 2 * w_a * w_b * cov_ab


def beta(cov_stock_market: float, var_market: float) -> float:
    """Beta = Cov(Stock, Market) / Var(Market)"""
    return cov_stock_market / var_market


def capm_expected_return(risk_free_rate: float, beta_value: float, market_return: float) -> float:
    """
    Capital Asset Pricing Model: the expected return a security should
    offer given its systematic (market) risk. E(R) = Rf + beta * (E(Rm) - Rf).
    """
    return risk_free_rate + beta_value * (market_return - risk_free_rate)


if __name__ == "__main__":
    rets = [-0.02, 0.06, 0.10]
    probs = [0.30, 0.40, 0.30]
    er = expected_return(rets, probs)
    print("Expected return:", round(er, 4))
    print("Std dev:", round(std_dev(rets, probs), 4))
    pvar = portfolio_variance_two_asset(0.5, 0.3742, 0.5, 0.2646, covariance(0.45, 0.3742, 0.2646))
    print("2-asset portfolio variance:", round(pvar, 6))
