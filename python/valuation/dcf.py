"""
Discounted Cash Flow (DCF) Valuation: the core method used in investment
banking / equity research to estimate what a company is "actually" worth,
independent of its current market price.
"""


def dcf_valuation(free_cash_flows: list[float], discount_rate: float, terminal_growth_rate: float,
                   shares_outstanding: float, net_debt: float = 0.0) -> dict:
    """
    free_cash_flows: projected FCF for each forecast year (e.g. next 5 years)
    discount_rate: WACC (Weighted Average Cost of Capital) -- the required
                   rate of return, blending cost of equity and cost of debt
    terminal_growth_rate: assumed perpetual growth rate after the forecast window
                           (should be modest, e.g. ~GDP growth, 2-3%)
    net_debt: total debt minus cash (subtracted to get equity value from enterprise value)

    Returns enterprise value, equity value, and implied per-share value.
    """
    n = len(free_cash_flows)
    pv_fcfs = [fcf / (1 + discount_rate) ** (i + 1) for i, fcf in enumerate(free_cash_flows)]

    # Terminal value via the Gordon Growth (perpetuity growth) method
    terminal_fcf = free_cash_flows[-1] * (1 + terminal_growth_rate)
    terminal_value = terminal_fcf / (discount_rate - terminal_growth_rate)
    pv_terminal_value = terminal_value / (1 + discount_rate) ** n

    enterprise_value = sum(pv_fcfs) + pv_terminal_value
    equity_value = enterprise_value - net_debt
    implied_share_price = equity_value / shares_outstanding

    return {
        "pv_of_forecast_fcfs": sum(pv_fcfs),
        "pv_of_terminal_value": pv_terminal_value,
        "enterprise_value": enterprise_value,
        "equity_value": equity_value,
        "implied_share_price": implied_share_price,
    }


def wacc(cost_of_equity: float, cost_of_debt: float, tax_rate: float,
         market_value_equity: float, market_value_debt: float) -> float:
    """
    Weighted Average Cost of Capital -- the discount rate used in a DCF,
    blending the required return to equity holders and debt holders,
    weighted by how much of each the company actually has.
    """
    total = market_value_equity + market_value_debt
    equity_weight = market_value_equity / total
    debt_weight = market_value_debt / total
    return equity_weight * cost_of_equity + debt_weight * cost_of_debt * (1 - tax_rate)


if __name__ == "__main__":
    w = wacc(cost_of_equity=0.10, cost_of_debt=0.05, tax_rate=0.21,
              market_value_equity=800, market_value_debt=200)
    print(f"WACC: {w:.4f}")

    result = dcf_valuation(
        free_cash_flows=[50, 55, 61, 67, 74],
        discount_rate=w,
        terminal_growth_rate=0.025,
        shares_outstanding=100,
        net_debt=150,
    )
    print(f"Enterprise Value: ${result['enterprise_value']:,.2f}M")
    print(f"Implied Share Price: ${result['implied_share_price']:,.2f}")


def wacc(market_value_equity: float, market_value_debt: float, cost_of_equity: float,
          cost_of_debt: float, tax_rate: float) -> dict:
    """
    Weighted Average Cost of Capital -- the blended required return a
    company's overall capital (both equity and debt investors together)
    demands, and the standard discount rate for DCF valuation (see
    dcf.py, which takes this exact number as its own discount_rate
    input). Debt's cost gets a tax shield since interest is
    tax-deductible; equity's doesn't.

    market_value_equity: market cap (shares outstanding x share price)
    market_value_debt: total interest-bearing debt, market value
                        (book value is a common, reasonable stand-in)
    cost_of_equity: required equity return, e.g. from CAPM
                     (see classical/risk_stats.py's capm_expected_return)
    cost_of_debt: pre-tax cost of debt, e.g. the company's average
                  interest rate or current bond yield
    tax_rate: corporate tax rate (for the interest tax shield)

    Returns the blended WACC plus the equity/debt weights used, so the
    caller can see the capital-structure mix driving the result.
    """
    total_value = market_value_equity + market_value_debt
    if total_value <= 0:
        raise ValueError("Combined equity + debt value must be positive.")

    weight_equity = market_value_equity / total_value
    weight_debt = market_value_debt / total_value
    after_tax_cost_of_debt = cost_of_debt * (1 - tax_rate)

    wacc_value = (weight_equity * cost_of_equity) + (weight_debt * after_tax_cost_of_debt)

    return {
        "wacc": wacc_value,
        "weight_equity": weight_equity,
        "weight_debt": weight_debt,
        "after_tax_cost_of_debt": after_tax_cost_of_debt,
    }
