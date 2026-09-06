"""
Risk-Adjusted Performance Metrics: Sharpe, Sortino, and Treynor ratios.
These answer "how much return am I getting per unit of risk taken?" --
the standard way professional investors compare strategies fairly.
"""
import numpy as np


def sharpe_ratio(returns: np.ndarray, risk_free_rate: float, periods_per_year: int = 252) -> float:
    """
    Sharpe Ratio = (Return - RiskFreeRate) / Volatility.
    Rewards return, penalizes ALL volatility (up and down moves both count as "risk").
    """
    excess_returns = returns - risk_free_rate / periods_per_year
    return np.sqrt(periods_per_year) * excess_returns.mean() / excess_returns.std()


def sortino_ratio(returns: np.ndarray, risk_free_rate: float, periods_per_year: int = 252) -> float:
    """
    Sortino Ratio = (Return - RiskFreeRate) / Downside Deviation.
    Like Sharpe, but only penalizes downside volatility -- doesn't punish a
    strategy for having big up days. Considered a fairer risk measure by many.
    """
    excess_returns = returns - risk_free_rate / periods_per_year
    downside_returns = excess_returns[excess_returns < 0]
    downside_deviation = downside_returns.std() if len(downside_returns) > 0 else 1e-9
    return np.sqrt(periods_per_year) * excess_returns.mean() / downside_deviation


def treynor_ratio(portfolio_return: float, risk_free_rate: float, beta: float) -> float:
    """
    Treynor Ratio = (Return - RiskFreeRate) / Beta.
    Like Sharpe, but measures return per unit of MARKET risk (beta) rather
    than total volatility -- useful for a portfolio that's part of a bigger,
    already-diversified whole.
    """
    return (portfolio_return - risk_free_rate) / beta


if __name__ == "__main__":
    rng = np.random.default_rng(42)
    daily_returns = rng.normal(loc=0.0006, scale=0.012, size=252)
    print("Sharpe Ratio:", round(sharpe_ratio(daily_returns, 0.045), 3))
    print("Sortino Ratio:", round(sortino_ratio(daily_returns, 0.045), 3))
    print("Treynor Ratio (12% return, 4.5% rf, beta=1.2):", round(treynor_ratio(0.12, 0.045, 1.2), 4))
