"""
Progressive (marginal) tax bracket calculator.
"""


def progressive_tax(taxable_income: float, brackets: list[tuple[float, float]]) -> dict:
    """
    Calculate tax owed under a progressive bracket system.

    brackets: list of (upper_bound, rate) tuples, in ascending order,
              e.g. [(11000, 0.10), (44725, 0.12), (float('inf'), 0.22)]
              upper_bound is the top of that bracket (not the width).

    Returns dict with total_tax, effective_rate, and per-bracket breakdown.
    """
    tax_owed = 0.0
    remaining = taxable_income
    lower = 0.0
    breakdown = []

    for upper, rate in brackets:
        if remaining <= 0:
            break
        width = min(upper, taxable_income) - lower
        if width <= 0:
            lower = upper
            continue
        tax_on_bracket = width * rate
        tax_owed += tax_on_bracket
        breakdown.append({"range": (lower, min(upper, taxable_income)), "rate": rate, "tax": tax_on_bracket})
        remaining -= width
        lower = upper

    effective_rate = tax_owed / taxable_income if taxable_income else 0.0
    return {"total_tax": tax_owed, "effective_rate": effective_rate, "breakdown": breakdown}


if __name__ == "__main__":
    # 2024 single-filer federal brackets (approximate, for illustration)
    brackets = [
        (11600, 0.10),
        (47150, 0.12),
        (100525, 0.22),
        (191950, 0.24),
        (243725, 0.32),
        (609350, 0.35),
        (float("inf"), 0.37),
    ]
    result = progressive_tax(140000, brackets)
    print("Total tax:", round(result["total_tax"], 2))
    print("Effective rate:", round(result["effective_rate"], 4))
