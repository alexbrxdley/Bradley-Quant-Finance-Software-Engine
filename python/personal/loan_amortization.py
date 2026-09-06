"""
Loan / Mortgage Amortization: standard amortizing loan schedule.
"""
import numpy_financial as npf


def monthly_payment(principal: float, annual_rate: float, years: float) -> float:
    """Standard fixed-rate loan payment (mortgage, auto loan, etc.)."""
    n = years * 12
    r = annual_rate / 12
    return -npf.pmt(r, n, principal)


def amortization_schedule(principal: float, annual_rate: float, years: float) -> list[dict]:
    """
    Full month-by-month amortization schedule: payment, interest portion,
    principal portion, and remaining balance.
    """
    n = int(years * 12)
    r = annual_rate / 12
    pmt = monthly_payment(principal, annual_rate, years)

    balance = principal
    schedule = []
    for month in range(1, n + 1):
        interest_payment = balance * r
        principal_payment = pmt - interest_payment
        balance -= principal_payment
        schedule.append({
            "month": month,
            "payment": pmt,
            "interest": interest_payment,
            "principal": principal_payment,
            "balance": max(balance, 0),
        })
    return schedule


def total_interest_paid(principal: float, annual_rate: float, years: float) -> float:
    """Total interest paid over the life of the loan."""
    schedule = amortization_schedule(principal, annual_rate, years)
    return sum(row["interest"] for row in schedule)


if __name__ == "__main__":
    pmt = monthly_payment(400000, 0.065, 30)
    print(f"Monthly payment (400k @ 6.5%, 30yr): ${pmt:,.2f}")
    total_interest = total_interest_paid(400000, 0.065, 30)
    print(f"Total interest paid over life of loan: ${total_interest:,.2f}")
