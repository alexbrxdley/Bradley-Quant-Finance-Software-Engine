"""
Capital budgeting formulas. Direct port of Finance_Formulas_Reference.xlsx,
'Capital Budgeting' tab.
"""
import numpy_financial as npf


def npv(rate: float, cash_flows: list[float]) -> float:
    """
    Net Present Value. cash_flows[0] is the initial outlay (negative),
    cash_flows[1:] are the subsequent inflows.
    """
    return npf.npv(rate, cash_flows)


def irr(cash_flows: list[float]) -> float:
    """Internal Rate of Return: the discount rate where NPV = 0."""
    return npf.irr(cash_flows)


def profitability_index(rate: float, cash_flows: list[float]) -> float:
    """
    Profitability Index = (NPV - InitialCF) / |InitialCF|
    (equivalently, PV of future cash flows / initial investment)
    """
    initial = cash_flows[0]
    return (npv(rate, cash_flows) - initial) / abs(initial)


def payback_period(initial_investment: float, annual_cash_flow: float) -> float:
    """Simple payback period assuming equal annual cash flows."""
    return initial_investment / annual_cash_flow


def after_tax_cash_flow(inflow: float, outflow: float, depreciation: float, tax_rate: float) -> float:
    """After-tax operating cash flow. CF = (Inflow-Outflow-Depr)*(1-TaxRate) + Depr"""
    return (inflow - outflow - depreciation) * (1 - tax_rate) + depreciation


def straight_line_depreciation(cost: float, salvage_value: float, useful_life: float) -> float:
    """Straight-line depreciation. Depr = (Cost - Salvage) / UsefulLife"""
    return (cost - salvage_value) / useful_life


if __name__ == "__main__":
    cfs = [-350, 115.5, 115.5, 115.5, 115.5, 115.5, 115.5, 115.5, 115.5, 115.5, 115.5]
    print("NPV @ 8%:", round(npv(0.08, cfs), 2))
    print("IRR:", round(irr(cfs), 4))
    print("Profitability Index @ 8%:", round(profitability_index(0.08, cfs), 4))
