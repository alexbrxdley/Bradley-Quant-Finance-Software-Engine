"""
Fundamental Ratio Analysis: the standard ratios used to evaluate a company's
valuation, profitability, and financial health from its financial statements.
"""


def valuation_ratios(price_per_share: float, eps: float, book_value_per_share: float,
                      revenue_per_share: float) -> dict:
    """P/E, P/B, P/S -- how expensive a stock is relative to its fundamentals."""
    return {
        "P/E (Price to Earnings)": price_per_share / eps if eps else None,
        "P/B (Price to Book)": price_per_share / book_value_per_share if book_value_per_share else None,
        "P/S (Price to Sales)": price_per_share / revenue_per_share if revenue_per_share else None,
    }


def profitability_ratios(net_income: float, revenue: float, total_equity: float, total_assets: float) -> dict:
    """Margins and returns -- how efficiently a company turns resources into profit."""
    return {
        "Net Margin": net_income / revenue if revenue else None,
        "ROE (Return on Equity)": net_income / total_equity if total_equity else None,
        "ROA (Return on Assets)": net_income / total_assets if total_assets else None,
    }


def liquidity_leverage_ratios(current_assets: float, current_liabilities: float, inventory: float,
                               total_debt: float, total_equity: float) -> dict:
    """Can the company pay its bills, and how much debt is it carrying?"""
    return {
        "Current Ratio": current_assets / current_liabilities if current_liabilities else None,
        "Quick Ratio": (current_assets - inventory) / current_liabilities if current_liabilities else None,
        "Debt-to-Equity": total_debt / total_equity if total_equity else None,
    }


if __name__ == "__main__":
    val = valuation_ratios(price_per_share=150, eps=6.0, book_value_per_share=25, revenue_per_share=40)
    print("Valuation:", {k: round(v, 2) for k, v in val.items()})

    prof = profitability_ratios(net_income=50, revenue=400, total_equity=200, total_assets=600)
    print("Profitability:", {k: round(v, 4) for k, v in prof.items()})
