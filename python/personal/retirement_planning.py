"""
Retirement Planning: projects 401k / Roth IRA growth using standard
future-value-of-annuity math (same formulas as classical/tvm.py, applied
to a real planning scenario).

This is an educational projection tool, not personalized financial advice.
Actual returns are never guaranteed and vary with market conditions.
"""


def project_retirement_balance(current_age: int, retirement_age: int, current_balance: float,
                                monthly_contribution: float, employer_match_pct: float,
                                annual_return: float) -> dict:
    """
    Projects year-by-year retirement account balance.

    employer_match_pct: employer match as a fraction of your contribution
                         (e.g. 0.5 = 50% match, matched dollar-for-dollar up to that rate)

    Returns dict with yearly balances (list) and final_balance.
    """
    years = retirement_age - current_age
    monthly_rate = annual_return / 12
    total_monthly_contribution = monthly_contribution * (1 + employer_match_pct)

    balance = current_balance
    yearly_balances = [balance]
    for year in range(years):
        for _month in range(12):
            balance = balance * (1 + monthly_rate) + total_monthly_contribution
        yearly_balances.append(balance)

    total_contributed = current_balance + total_monthly_contribution * 12 * years
    return {
        "years": years,
        "yearly_balances": yearly_balances,
        "final_balance": balance,
        "total_contributed": total_contributed,
        "total_growth": balance - total_contributed,
    }


def contribution_needed_for_goal(current_age: int, retirement_age: int, current_balance: float,
                                  goal_balance: float, employer_match_pct: float, annual_return: float) -> float:
    """
    Solve (numerically) for the monthly contribution needed to hit a target
    retirement balance.
    """
    from scipy.optimize import brentq

    def f(monthly_contribution):
        result = project_retirement_balance(
            current_age, retirement_age, current_balance,
            monthly_contribution, employer_match_pct, annual_return
        )
        return result["final_balance"] - goal_balance

    return brentq(f, 0, goal_balance)


def load_contribution_limits() -> dict:
    """Loads 401k contribution limits from settings.json -- the single source
    of truth, so you only need to update one place when limits change each year."""
    import json
    import os
    settings_path = os.path.join(os.path.dirname(__file__), "..", "..", "settings.json")
    with open(settings_path) as f:
        settings = json.load(f)
    return settings.get("retirement", {})


def check_contribution_realism(annual_contribution: float, age: int) -> str | None:
    """
    Compares an entered ANNUAL contribution against 401k employee
    contribution limits loaded from settings.json. Excludes employer
    match, which isn't subject to the same cap.

    IMPORTANT: IRS contribution limits change every year, and this
    project's knowledge may lag the current year. Verify the real,
    current-year limit at irs.gov and update settings.json accordingly --
    don't take the numbers here as authoritative without checking.

    Returns a warning string if the entered amount exceeds the configured
    limit for that age group, or None if it's within bounds. This is a
    soft warning, not a block -- the calculation still runs either way.
    """
    limits = load_contribution_limits()
    if 60 <= age <= 63:
        limit = limits.get("annual_401k_limit_60_to_63", 34750)
    elif age >= 50:
        limit = limits.get("annual_401k_limit_50_plus", 32000)
    else:
        limit = limits.get("annual_401k_limit_under_50", 23500)

    if annual_contribution > limit:
        return (
            f"NOTE: ${annual_contribution:,.0f}/year is above the 401k employee contribution limit of "
            f"${limit:,.0f}/year configured in settings.json for your age group. IRS limits change yearly "
            f"and this may be out of date -- verify the current figure at irs.gov and update settings.json "
            f"if needed. The calculation below still runs with the number as entered."
        )
    return None


if __name__ == "__main__":
    result = project_retirement_balance(
        current_age=25, retirement_age=65, current_balance=5000,
        monthly_contribution=500, employer_match_pct=0.5, annual_return=0.07
    )
    print(f"Final balance at retirement: ${result['final_balance']:,.2f}")
    print(f"Total contributed: ${result['total_contributed']:,.2f}")
    print(f"Total growth from compounding: ${result['total_growth']:,.2f}")


def monte_carlo_retirement_simulation(current_age: int, retirement_age: int, current_balance: float,
                                       monthly_contribution: float, employer_match_pct: float,
                                       expected_return: float, return_volatility: float,
                                       n_simulations: int = 2000, target_balance: float = None,
                                       seed: int = 42) -> dict:
    """
    project_retirement_balance() above assumes the exact same fixed
    return every single year -- real markets don't work that way, and
    the *order* returns arrive in matters (a crash right before
    retirement hurts far more than one decades earlier), not just
    their average. This runs n_simulations independent random paths,
    each year's return drawn from a normal distribution around
    expected_return with return_volatility as its spread, and reports
    the actual distribution of outcomes that produces -- including,
    if target_balance is given, what fraction of simulated paths
    actually reached it. Takes the same monthly_contribution/
    employer_match_pct inputs as project_retirement_balance() (same
    0-1 fraction convention) so the two tools are directly comparable
    rather than silently assuming a different contribution amount.
    """
    import numpy as np
    rng = np.random.default_rng(seed)
    n_years = retirement_age - current_age
    total_monthly_contribution = monthly_contribution * (1 + employer_match_pct)
    annual_contribution = total_monthly_contribution * 12

    final_balances = np.zeros(n_simulations)
    for sim in range(n_simulations):
        balance = current_balance
        yearly_returns = rng.normal(expected_return, return_volatility, n_years)
        for r in yearly_returns:
            balance = balance * (1 + r) + annual_contribution
        final_balances[sim] = balance

    result = {
        "median_balance": float(np.median(final_balances)),
        "p10_balance": float(np.percentile(final_balances, 10)),
        "p90_balance": float(np.percentile(final_balances, 90)),
        "mean_balance": float(np.mean(final_balances)),
        "final_balances": final_balances,
    }
    if target_balance is not None:
        result["probability_of_success"] = float(np.mean(final_balances >= target_balance))
    return result
