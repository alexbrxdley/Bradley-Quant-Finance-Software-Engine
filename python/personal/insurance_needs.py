"""
Life Insurance Needs Estimator: the DIME method (Debt, Income, Mortgage,
Education) -- a standard, widely-taught rule-of-thumb framework for
estimating how much term life insurance coverage a family might need.
Not a substitute for a full needs analysis from a licensed agent, which
would also account for existing coverage, other assets, and specifics
of your situation.
"""


def dime_method(total_debt: float, annual_income: float, years_of_income_replacement: float,
                 remaining_mortgage_balance: float, future_education_costs: float) -> dict:
    """
    D - Debt (excluding mortgage, e.g. credit cards, car loans, student loans)
    I - Income replacement (annual income x number of years dependents would need support)
    M - Mortgage (remaining balance, to pay off the home)
    E - Education (estimated future costs, e.g. college for children)
    """
    income_replacement = annual_income * years_of_income_replacement
    total_need = total_debt + income_replacement + remaining_mortgage_balance + future_education_costs
    return {
        "debt": total_debt,
        "income_replacement": income_replacement,
        "mortgage": remaining_mortgage_balance,
        "education": future_education_costs,
        "total_coverage_need": total_need,
    }


if __name__ == "__main__":
    result = dime_method(
        total_debt=15000, annual_income=80000, years_of_income_replacement=10,
        remaining_mortgage_balance=250000, future_education_costs=100000,
    )
    print(f"Total estimated coverage need: ${result['total_coverage_need']:,.2f}")
