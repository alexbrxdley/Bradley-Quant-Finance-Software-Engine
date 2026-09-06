"""
Risk Analysis: Value at Risk (VaR) and Conditional VaR (CVaR / Expected Shortfall).
"""
import numpy as np
from scipy.stats import norm


def historical_var(returns: np.ndarray, confidence: float = 0.95) -> float:
    """
    Historical VaR: the loss at the given confidence level, read directly off
    the empirical distribution of historical returns. Returned as a positive
    number representing a loss (e.g. 0.03 = a 3% loss).
    """
    return -np.percentile(returns, (1 - confidence) * 100)


def parametric_var(mean_return: float, std_dev: float, confidence: float = 0.95) -> float:
    """
    Parametric (variance-covariance) VaR, assuming normally distributed returns.
    """
    z = norm.ppf(1 - confidence)
    return -(mean_return + z * std_dev)


def monte_carlo_var(mean_return: float, std_dev: float, confidence: float = 0.95,
                     n_simulations: int = 100_000, time_horizon: float = 1.0,
                     seed: int | None = 42) -> dict:
    """
    Monte Carlo VaR/CVaR: simulates many possible portfolio return
    outcomes under a normal-returns assumption, then reads the loss
    threshold and tail average directly off the simulated
    distribution -- same underlying assumption as parametric_var, but
    empirical rather than closed-form, which generalizes to a
    different return distribution if one is substituted in later.
    Should converge close to parametric_var's result for the same
    inputs given a large enough n_simulations, since both are modeling
    the same normal distribution.
    """
    rng = np.random.default_rng(seed)
    simulated_returns = rng.normal(
        loc=mean_return * time_horizon, scale=std_dev * np.sqrt(time_horizon), size=n_simulations,
    )
    var = -np.percentile(simulated_returns, (1 - confidence) * 100)
    tail_losses = simulated_returns[simulated_returns <= -var]
    cvar = -tail_losses.mean() if len(tail_losses) > 0 else var
    return {"var": var, "cvar": cvar, "n_simulations": n_simulations}


def historical_cvar(returns: np.ndarray, confidence: float = 0.95) -> float:
    """
    Historical CVaR (Expected Shortfall): the average loss in the tail beyond
    the VaR threshold. Always >= VaR at the same confidence level.
    """
    var_threshold = -historical_var(returns, confidence)
    tail_losses = returns[returns <= var_threshold]
    return -tail_losses.mean() if len(tail_losses) > 0 else historical_var(returns, confidence)


def portfolio_drawdown(cumulative_returns: np.ndarray) -> dict:
    """
    Maximum drawdown of a cumulative return series (e.g. (1+r).cumprod()).
    Returns the max drawdown (positive number = magnitude of the drop) and
    the full drawdown series for charting.
    """
    running_max = np.maximum.accumulate(cumulative_returns)
    drawdown = (cumulative_returns - running_max) / running_max
    return {"max_drawdown": -drawdown.min(), "drawdown_series": drawdown}


if __name__ == "__main__":
    rng = np.random.default_rng(42)
    daily_returns = rng.normal(loc=0.0005, scale=0.015, size=1000)  # mock daily return series
    print("Historical 95% VaR:", round(historical_var(daily_returns, 0.95), 4))
    print("Historical 95% CVaR:", round(historical_cvar(daily_returns, 0.95), 4))
    print("Parametric 95% VaR:", round(parametric_var(daily_returns.mean(), daily_returns.std(), 0.95), 4))
