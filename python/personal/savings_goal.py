"""
Savings Goal Calculator (Sinking Fund): how much to save per month to hit
a target amount by a target date -- e.g. a house down payment, a wedding,
a car. Same math as classical/tvm.py's annuity formulas, applied to a
concrete planning question.
"""


def monthly_savings_needed(goal_amount: float, months: float, annual_return: float = 0.0,
                            current_savings: float = 0.0) -> float:
    """
    Solve for the monthly contribution needed to reach goal_amount in `months`,
    given a (possibly zero) rate of return on the savings.
    """
    remaining_goal = goal_amount - current_savings * (1 + annual_return / 12) ** months
    if remaining_goal <= 0:
        return 0.0
    if annual_return == 0:
        return remaining_goal / months
    r = annual_return / 12
    # Future value of an ordinary annuity, solved for PMT
    return remaining_goal * r / ((1 + r) ** months - 1)


def rule_of_72(annual_return: float) -> float:
    """
    Quick mental-math estimate: years to double your money = 72 / (rate as a
    percentage). E.g. at 8% annual return, money doubles in about 9 years.
    A rough approximation, not exact -- useful for quick intuition only.
    """
    return 72 / (annual_return * 100)


if __name__ == "__main__":
    monthly = monthly_savings_needed(goal_amount=30000, months=36, annual_return=0.04, current_savings=5000)
    print(f"Monthly savings needed: ${monthly:,.2f}")
    print(f"Rule of 72 at 8% return: money doubles in ~{rule_of_72(0.08):.1f} years")
