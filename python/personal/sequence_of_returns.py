"""
Sequence-of-Returns Risk Demonstration: shows, with real math, why the ORDER
of investment returns matters during retirement withdrawals -- not just the
average return. This is a pure math demonstration, not a prediction of any
real market's future returns.
"""


def simulate_withdrawal_sequence(starting_balance: float, annual_returns: list[float],
                                  annual_withdrawal: float) -> dict:
    """
    Simulates a portfolio balance over time given a specific ORDER of annual
    returns, with a fixed annual withdrawal (taken at the start of each year).

    Returns the year-by-year balance and whether the portfolio survived.
    """
    balance = starting_balance
    balances = [balance]
    depleted_in_year = None

    for year, r in enumerate(annual_returns, start=1):
        balance -= annual_withdrawal
        if balance <= 0:
            depleted_in_year = year
            balance = 0
            balances.append(balance)
            break
        balance *= (1 + r)
        balances.append(balance)

    return {"balances": balances, "ending_balance": balance, "depleted_in_year": depleted_in_year}


def compare_forward_vs_reverse_sequence(starting_balance: float, annual_returns: list[float],
                                         annual_withdrawal: float) -> dict:
    """
    Runs the SAME set of annual returns in original order vs. reversed order.
    The average return is identical either way -- only the ending balance differs,
    which is the entire point of sequence-of-returns risk.
    """
    forward = simulate_withdrawal_sequence(starting_balance, annual_returns, annual_withdrawal)
    reverse = simulate_withdrawal_sequence(starting_balance, list(reversed(annual_returns)), annual_withdrawal)
    return {"forward_order": forward, "reversed_order": reverse}


if __name__ == "__main__":
    # A sequence with a rough start (crash in years 1-2) vs a rough end
    returns = [-0.20, -0.10, 0.08, 0.12, 0.10, 0.09, 0.07, 0.11, 0.06, 0.08]
    result = compare_forward_vs_reverse_sequence(
        starting_balance=1_000_000, annual_returns=returns, annual_withdrawal=50000
    )
    avg_return = sum(returns) / len(returns)
    print(f"Average annual return (same both ways): {avg_return:.4f}")
    print(f"Forward order ending balance:  ${result['forward_order']['ending_balance']:,.2f}")
    print(f"Reversed order ending balance: ${result['reversed_order']['ending_balance']:,.2f}")
