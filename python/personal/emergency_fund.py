"""
Emergency Fund Calculator: standard guidance is 3-6 months of essential
expenses in an easily-accessible account, before investing aggressively.
"""


def emergency_fund_target(monthly_essential_expenses: float, months_of_coverage: float = 6) -> float:
    """Target emergency fund size."""
    return monthly_essential_expenses * months_of_coverage


def months_covered_by_current_savings(current_emergency_savings: float, monthly_essential_expenses: float) -> float:
    """How many months your current savings would cover, at current spending."""
    if monthly_essential_expenses == 0:
        return float("inf")
    return current_emergency_savings / monthly_essential_expenses


def months_to_reach_target(current_savings: float, target: float, monthly_contribution: float) -> float:
    """How many months of saving at a fixed rate to close the gap."""
    gap = target - current_savings
    if gap <= 0:
        return 0
    if monthly_contribution <= 0:
        return float("inf")
    return gap / monthly_contribution


if __name__ == "__main__":
    target = emergency_fund_target(3500, months_of_coverage=6)
    print(f"Target emergency fund (6 months): ${target:,.2f}")
    months_to_go = months_to_reach_target(current_savings=5000, target=target, monthly_contribution=400)
    print(f"Months to reach target at $400/mo: {months_to_go:.1f}")
