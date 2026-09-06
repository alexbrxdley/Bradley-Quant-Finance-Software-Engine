"""
Real Estate Investment Analysis: the standard metrics used to evaluate a
rental property as an investment.
"""
import numpy_financial as npf


def cap_rate(net_operating_income: float, property_value: float) -> float:
    """
    Cap Rate (Capitalization Rate) = NOI / Property Value.
    The unlevered (no-mortgage) annual return the property generates.
    Higher cap rate = cheaper relative to income, but often reflects higher risk/location.
    """
    return net_operating_income / property_value


def cash_on_cash_return(annual_pretax_cash_flow: float, total_cash_invested: float) -> float:
    """
    Cash-on-Cash Return = Annual Cash Flow / Actual Cash Invested (down payment + closing costs).
    Unlike cap rate, this accounts for the mortgage -- it's the return on YOUR money, not the property's.
    """
    return annual_pretax_cash_flow / total_cash_invested


def net_operating_income(gross_rental_income: float, vacancy_loss: float, operating_expenses: float) -> float:
    """NOI = Gross Rental Income - Vacancy Loss - Operating Expenses (excludes mortgage payments)."""
    return gross_rental_income - vacancy_loss - operating_expenses


def mortgage_payment(loan_amount: float, annual_rate: float, years: float) -> float:
    """Standard fixed-rate mortgage payment (same math as personal/loan_amortization.py)."""
    n = years * 12
    r = annual_rate / 12
    return -npf.pmt(r, n, loan_amount)


def rental_property_summary(purchase_price: float, down_payment_pct: float, closing_costs: float,
                             annual_rate: float, loan_years: float, gross_rental_income: float,
                             vacancy_rate: float, operating_expenses: float) -> dict:
    """Full summary combining all the above into one rental property analysis."""
    down_payment = purchase_price * down_payment_pct
    loan_amount = purchase_price - down_payment
    total_cash_invested = down_payment + closing_costs

    vacancy_loss = gross_rental_income * vacancy_rate
    noi = net_operating_income(gross_rental_income, vacancy_loss, operating_expenses)

    monthly_mortgage = mortgage_payment(loan_amount, annual_rate, loan_years)
    annual_mortgage = monthly_mortgage * 12
    annual_cash_flow = noi - annual_mortgage

    return {
        "down_payment": down_payment,
        "loan_amount": loan_amount,
        "total_cash_invested": total_cash_invested,
        "noi": noi,
        "annual_mortgage_payments": annual_mortgage,
        "annual_cash_flow": annual_cash_flow,
        "cap_rate": cap_rate(noi, purchase_price),
        "cash_on_cash_return": cash_on_cash_return(annual_cash_flow, total_cash_invested),
    }


if __name__ == "__main__":
    result = rental_property_summary(
        purchase_price=350000, down_payment_pct=0.20, closing_costs=8000,
        annual_rate=0.065, loan_years=30, gross_rental_income=36000,
        vacancy_rate=0.05, operating_expenses=9000,
    )
    print(f"NOI: ${result['noi']:,.2f}")
    print(f"Cap Rate: {result['cap_rate']:.4f}")
    print(f"Cash-on-Cash Return: {result['cash_on_cash_return']:.4f}")


def multi_year_total_return(cash_invested: float, annual_cash_flows: list[float],
                             purchase_price: float, appreciation_rate: float,
                             remaining_loan_balance: float, selling_cost_pct: float = 0.06) -> dict:
    """
    cap_rate()/cash_on_cash_return() above are single-year snapshots --
    this instead looks at the whole holding period: the cash flow each
    year PLUS what selling the property nets at the end (appreciated
    value, minus the remaining mortgage balance, minus selling costs
    like agent commission), then solves for the investment's actual
    IRR across the full timeline. That's the number that answers "was
    this actually a good investment over the years I held it", not
    just "how is it performing this year".

    annual_cash_flows: one entry per year held (e.g. from
                        rental_property_summary()'s own cash flow)
    appreciation_rate: assumed annual property value growth
    remaining_loan_balance: mortgage principal still owed at sale
    """
    n_years = len(annual_cash_flows)
    projected_sale_price = purchase_price * (1 + appreciation_rate) ** n_years
    selling_costs = projected_sale_price * selling_cost_pct
    net_sale_proceeds = projected_sale_price - selling_costs - remaining_loan_balance

    cash_flow_timeline = [-cash_invested] + list(annual_cash_flows)
    cash_flow_timeline[-1] += net_sale_proceeds  # sale proceeds land in the final year

    total_cash_received = sum(annual_cash_flows) + net_sale_proceeds
    irr_result = npf.irr(cash_flow_timeline)

    return {
        "projected_sale_price": projected_sale_price,
        "selling_costs": selling_costs,
        "net_sale_proceeds": net_sale_proceeds,
        "total_cash_received": total_cash_received,
        "total_profit": total_cash_received - cash_invested,
        "irr": irr_result,
        "cash_flow_timeline": cash_flow_timeline,
    }
