"""
Debt Payoff Strategies: Avalanche (highest interest rate first) vs.
Snowball (smallest balance first).
"""


def simulate_payoff(debts: list[dict], extra_monthly_payment: float, strategy: str = "avalanche") -> dict:
    """
    debts: list of {"name": str, "balance": float, "rate": float, "min_payment": float}
    strategy: "avalanche" (highest rate first) or "snowball" (smallest balance first)

    Returns months_to_payoff, total_interest_paid, and payoff order.
    """
    debts = [dict(d) for d in debts]  # copy so we don't mutate the input
    month = 0
    total_interest = 0.0
    payoff_order = []

    while any(d["balance"] > 0.01 for d in debts):
        month += 1
        active = [d for d in debts if d["balance"] > 0.01]

        # accrue interest and pay minimums
        for d in active:
            interest = d["balance"] * (d["rate"] / 12)
            total_interest += interest
            d["balance"] += interest
            pay = min(d["min_payment"], d["balance"])
            d["balance"] -= pay

        # apply extra payment to the priority target
        active = [d for d in debts if d["balance"] > 0.01]
        if not active:
            break
        if strategy == "avalanche":
            target = max(active, key=lambda d: d["rate"])
        else:  # snowball
            target = min(active, key=lambda d: d["balance"])

        extra = min(extra_monthly_payment, target["balance"])
        target["balance"] -= extra

        for d in debts:
            if d["balance"] <= 0.01 and d["name"] not in [p["name"] for p in payoff_order]:
                payoff_order.append({"name": d["name"], "month_paid_off": month})

        if month > 1200:  # 100-year safety cap
            break

    return {"months_to_payoff": month, "total_interest_paid": total_interest, "payoff_order": payoff_order}


if __name__ == "__main__":
    debts = [
        {"name": "Credit Card", "balance": 6000, "rate": 0.22, "min_payment": 150},
        {"name": "Car Loan", "balance": 4000, "rate": 0.06, "min_payment": 300},
        {"name": "Student Loan", "balance": 25000, "rate": 0.05, "min_payment": 250},
    ]
    avalanche = simulate_payoff(debts, extra_monthly_payment=300, strategy="avalanche")
    snowball = simulate_payoff(debts, extra_monthly_payment=300, strategy="snowball")
    print("Avalanche:", avalanche["months_to_payoff"], "months, $",
          round(avalanche["total_interest_paid"], 2), "interest")
    print("Snowball:", snowball["months_to_payoff"], "months, $",
          round(snowball["total_interest_paid"], 2), "interest")
