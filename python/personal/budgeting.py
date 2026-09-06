"""
Budgeting: the 50/30/20 rule (a common, widely-taught budgeting framework --
not the only valid approach, just a standard starting point).
"""


def fifty_thirty_twenty(monthly_take_home_pay: float) -> dict:
    """
    50% Needs (rent, groceries, utilities, minimum debt payments)
    30% Wants (dining out, entertainment, subscriptions)
    20% Savings & extra debt payoff
    """
    return {
        "needs": monthly_take_home_pay * 0.50,
        "wants": monthly_take_home_pay * 0.30,
        "savings_and_debt_payoff": monthly_take_home_pay * 0.20,
    }


def custom_budget(monthly_take_home_pay: float, category_percentages: dict) -> dict:
    """category_percentages: dict of {category_name: fraction}, should sum to ~1.0"""
    total_pct = sum(category_percentages.values())
    return {
        "categories": {cat: monthly_take_home_pay * pct for cat, pct in category_percentages.items()},
        "total_allocated_pct": total_pct,
        "unallocated": monthly_take_home_pay * (1 - total_pct),
    }


if __name__ == "__main__":
    result = fifty_thirty_twenty(5000)
    print(f"Needs: ${result['needs']:,.2f}")
    print(f"Wants: ${result['wants']:,.2f}")
    print(f"Savings & debt payoff: ${result['savings_and_debt_payoff']:,.2f}")
