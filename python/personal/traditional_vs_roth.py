"""
Traditional (pre-tax) vs. Roth (post-tax) comparison: the standard textbook
math for comparing the two tax treatments, given assumptions about your
current and future tax rate. This does NOT know your actual future tax
rate (nobody does) -- it shows you the math under whatever assumption you
give it, so you can see how sensitive the answer is to that assumption.
"""


def compare_traditional_vs_roth(annual_contribution: float, years: float, annual_return: float,
                                 current_tax_rate: float, retirement_tax_rate: float) -> dict:
    """
    Traditional: contribute the full annual_contribution pre-tax, grows tax-deferred,
                 taxed at retirement_tax_rate on withdrawal.
    Roth: contribute annual_contribution but pay current_tax_rate on it FIRST
          (so less actually goes in), grows tax-free, no tax on withdrawal.

    This assumes the same pre-tax dollars are available to contribute either way,
    which is the standard, fair way to compare the two.
    """
    r = annual_return
    n = years

    # Future value of an ordinary annuity of contributions
    fv_factor = ((1 + r) ** n - 1) / r if r != 0 else n

    # Traditional: full contribution grows, then taxed on the way out
    traditional_fv_pretax = annual_contribution * fv_factor
    traditional_fv_after_tax = traditional_fv_pretax * (1 - retirement_tax_rate)

    # Roth: contribution is reduced by current tax rate before it's invested, grows tax-free
    roth_contribution_after_tax = annual_contribution * (1 - current_tax_rate)
    roth_fv_after_tax = roth_contribution_after_tax * fv_factor

    return {
        "traditional_after_tax_value": traditional_fv_after_tax,
        "roth_after_tax_value": roth_fv_after_tax,
        "difference": roth_fv_after_tax - traditional_fv_after_tax,
        "note": "If current_tax_rate == retirement_tax_rate, these are mathematically identical. "
                "Roth wins if your retirement tax rate ends up higher than your current rate, and vice versa.",
    }


if __name__ == "__main__":
    # Same tax rate now and later -- should be identical
    same_rate = compare_traditional_vs_roth(7000, 30, 0.07, 0.22, 0.22)
    print("Same tax rate now & retirement:")
    print(f"  Traditional: ${same_rate['traditional_after_tax_value']:,.2f}")
    print(f"  Roth:        ${same_rate['roth_after_tax_value']:,.2f}")

    # Higher tax rate now (early career vs. assumed lower retirement rate)
    diff_rate = compare_traditional_vs_roth(7000, 30, 0.07, 0.32, 0.22)
    print("\nHigher current tax rate (32%) vs. lower retirement rate (22%):")
    print(f"  Traditional: ${diff_rate['traditional_after_tax_value']:,.2f}")
    print(f"  Roth:        ${diff_rate['roth_after_tax_value']:,.2f}")
