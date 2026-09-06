"""
Student loan repayment strategy comparison: Standard 10-year fixed
amortization vs. Income-Driven Repayment (IDR).
"""


def standard_repayment(principal: float, annual_rate: float, years: float = 10.0) -> dict:
    """
    The default federal repayment plan: a fixed monthly payment over
    (typically) 10 years, identical amortization math to any other
    fixed-rate loan (see personal/loan_amortization.py).
    """
    monthly_rate = annual_rate / 12
    n = int(years * 12)
    monthly_payment = principal * monthly_rate / (1 - (1 + monthly_rate) ** -n) if monthly_rate > 0 else principal / n
    total_paid = monthly_payment * n
    return {
        "monthly_payment": monthly_payment,
        "total_paid": total_paid,
        "total_interest": total_paid - principal,
        "years_to_payoff": years,
    }


def income_driven_repayment(principal: float, annual_rate: float, agi: float,
                             family_size: int = 1, income_pct: float = 0.10,
                             poverty_line_multiple: float = 1.5, max_years: float = 20.0) -> dict:
    """
    Income-Driven Repayment (the shape shared by IBR/PAYE/SAVE-style
    plans): the monthly payment is a percentage of "discretionary
    income" -- AGI minus a multiple of the federal poverty guideline
    for the borrower's family size -- rather than a fixed amortization
    payment. Since that payment can be smaller than the interest
    accruing each month (especially early on, at a lower income),
    the balance can actually grow before it shrinks; any balance still
    remaining after max_years is forgiven (simplified -- real plans
    have additional rules this doesn't attempt to model).

    2024 federal poverty guideline (48 contiguous states, 1-person
    household) is used as the poverty_line base; +$5,380 per
    additional family member is the standard federal increment.
    """
    poverty_line_base = 15060.0  # 2024 HHS guideline, 1-person household
    poverty_line = poverty_line_base + max(family_size - 1, 0) * 5380.0
    discretionary_income = max(agi - poverty_line_multiple * poverty_line, 0)
    annual_payment = discretionary_income * income_pct
    monthly_payment = annual_payment / 12

    monthly_rate = annual_rate / 12
    balance = principal
    total_paid = 0.0
    month = 0
    max_months = int(max_years * 12)
    balances = [balance]
    while balance > 0 and month < max_months:
        interest = balance * monthly_rate
        balance = balance + interest - monthly_payment
        balance = max(balance, 0)
        total_paid += monthly_payment
        month += 1
        balances.append(balance)

    forgiven_amount = balance if month >= max_months else 0.0

    return {
        "monthly_payment": monthly_payment,
        "total_paid": total_paid,
        "months_to_payoff_or_forgiveness": month,
        "years_to_payoff_or_forgiveness": month / 12,
        "forgiven_amount": forgiven_amount,
        "balance_over_time": balances,
    }
