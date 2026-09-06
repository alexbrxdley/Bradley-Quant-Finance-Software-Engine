"""
Debt-to-Income (DTI) Ratio: a standard metric lenders use to assess how much
of your income already goes to debt payments -- relevant when you're
thinking about taking on new debt (like a mortgage).
"""


def dti_ratio(monthly_debt_payments: float, gross_monthly_income: float) -> dict:
    """
    Standard lending guidance (not a hard rule): DTI below 36% is generally
    considered healthy; above 43% often makes mortgage qualification harder.
    """
    ratio = monthly_debt_payments / gross_monthly_income if gross_monthly_income else 0
    if ratio < 0.36:
        assessment = "Healthy -- typically well within lending guidelines"
    elif ratio < 0.43:
        assessment = "Borderline -- within many lenders' limits, but less room to spare"
    else:
        assessment = "High -- likely to make new borrowing (e.g. a mortgage) harder to qualify for"
    return {"dti_ratio": ratio, "assessment": assessment}


if __name__ == "__main__":
    result = dti_ratio(monthly_debt_payments=1800, gross_monthly_income=6000)
    print(f"DTI Ratio: {result['dti_ratio']:.4f}")
    print(f"Assessment: {result['assessment']}")
