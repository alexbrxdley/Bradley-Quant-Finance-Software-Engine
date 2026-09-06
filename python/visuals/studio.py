"""
Visualization Studio: the interactive CLI flow.

For a chosen metric: collects inputs, computes results ONCE, then generates
EVERY applicable visualization from that same data. Because chart generation
is separated from data collection, switching to the red-green color-coded
version re-renders from the SAME data -- no re-entering numbers.

After generating: save individually, combine into a same-metric dashboard,
switch to red-green color-coded versions, or add one visualization to a
running cross-metric dashboard cart and keep going with other metrics.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from classical import risk_stats, bonds, capital_budgeting, tvm, options, taxes
from quant import portfolio_optimization, option_pricing, risk_analysis, performance_metrics
from personal import (retirement_planning, loan_amortization, debt_payoff, net_worth, budgeting,
                       debt_to_income, emergency_fund, savings_goal, traditional_vs_roth,
                       insurance_needs, asset_allocation_questionnaire, sequence_of_returns)
from valuation import dcf, ratios
from real_estate import real_estate
from stock_market import trend_analysis
from visuals import charts, tables, dashboard


def _prompt_float(label):
    return float(input(f"  {label}: ").strip())


def _prompt_int(label):
    return int(input(f"  {label}: ").strip())


def _prompt_str(label):
    return input(f"  {label}: ").strip()


# ---------------------------------------------------------------------------
# Each metric = (collect_fn, generate_fn)
#   collect_fn() -> data dict (prompts the user, computes results)
#   generate_fn(data, color_mode) -> list of (label, path) -- ALL applicable
#     visualizations for that metric, rendered in the given color mode
# ---------------------------------------------------------------------------

def collect_budget():
    income = _prompt_float("Monthly take-home pay")
    result = budgeting.fifty_thirty_twenty(income)
    return {"income": income, "labels": ["Needs", "Wants", "Savings"],
            "values": [result["needs"], result["wants"], result["savings_and_debt_payoff"]]}


def generate_budget(data, color_mode):
    labels, values, income = data["labels"], data["values"], data["income"]
    return [
        ("Bar Chart", charts.bar_chart(labels, values, "Budget Breakdown", "$",
                                        color_mode=color_mode, filename=f"budget_bar_{color_mode}.png")),
        ("Waterfall Chart", charts.waterfall_chart(
            ["Income"] + labels, [income, -values[0], -values[1], -values[2]],
            "Budget Waterfall", color_mode=color_mode, filename=f"budget_waterfall_{color_mode}.png")),
        ("Sankey (Money Flow)", charts.sankey_diagram(
            [("Take-Home Pay", "Needs", values[0]), ("Take-Home Pay", "Wants", values[1]),
             ("Take-Home Pay", "Savings", values[2])], "Money Flow",
            color_mode=color_mode, filename=f"budget_sankey_{color_mode}.png")),
    ]


def collect_retirement():
    age = _prompt_int("Current age")
    retire_age = _prompt_int("Target retirement age")
    balance = _prompt_float("Current balance (one-time total, not monthly)")
    annual_contribution = _prompt_float("YOUR annual contribution amount (not per month)")
    match = _prompt_float("Employer match (fraction of YOUR contribution, e.g. 0.5 for 50%)")
    ret = _prompt_float("Expected annual rate of return (e.g. 0.07 for 7%)")
    warning = retirement_planning.check_contribution_realism(annual_contribution, age)
    if warning:
        print(f"\n  {warning}\n")
    contribution = annual_contribution / 12
    print(f"  (-> ${contribution:,.2f}/month, used in the calculation)")
    result = retirement_planning.project_retirement_balance(age, retire_age, balance, contribution, match, ret)
    return {"ages": list(range(age, age + len(result["yearly_balances"]))), "balances": result["yearly_balances"]}


def generate_retirement(data, color_mode):
    return [
        ("Line Trend Chart", charts.line_trend_chart(
            data["ages"], {"Balance": data["balances"]}, "Retirement Growth", "Age", "$",
            color_mode=color_mode, filename=f"retirement_line_{color_mode}.png")),
        ("Momentum Chart", charts.momentum_chart(
            data["ages"], data["balances"], "Retirement Growth Momentum", "$",
            color_mode=color_mode, filename=f"retirement_momentum_{color_mode}.png")),
    ]


def collect_debt_payoff():
    n = _prompt_int("Number of debts")
    debts = []
    for i in range(n):
        print(f"  Debt {i+1}:")
        name = _prompt_str("    Name")
        bal = _prompt_float("    Balance")
        rate = _prompt_float("    Annual interest rate")
        min_pmt = _prompt_float("    Minimum monthly payment")
        debts.append({"name": name, "balance": bal, "rate": rate, "min_payment": min_pmt})
    extra = _prompt_float("Extra monthly payment")
    avalanche = debt_payoff.simulate_payoff(debts, extra, "avalanche")
    snowball = debt_payoff.simulate_payoff(debts, extra, "snowball")
    return {"avalanche": avalanche, "snowball": snowball}


def generate_debt_payoff(data, color_mode):
    avalanche, snowball = data["avalanche"], data["snowball"]
    return [
        ("Bar Chart (Months)", charts.bar_chart(
            ["Avalanche", "Snowball"], [avalanche["months_to_payoff"], snowball["months_to_payoff"]],
            "Months to Debt-Free", "Months", color_mode=color_mode, filename=f"debt_months_{color_mode}.png")),
        ("Bar Chart (Interest)", charts.bar_chart(
            ["Avalanche", "Snowball"], [avalanche["total_interest_paid"], snowball["total_interest_paid"]],
            "Total Interest Paid", "$", color_mode=color_mode, filename=f"debt_interest_{color_mode}.png")),
        ("Tornado Chart", charts.tornado_chart(
            ["Months Saved", "Interest Saved"],
            [snowball["months_to_payoff"] - avalanche["months_to_payoff"],
             snowball["total_interest_paid"] - avalanche["total_interest_paid"]],
            "Avalanche Advantage Over Snowball", color_mode=color_mode, filename=f"debt_tornado_{color_mode}.png")),
    ]


def collect_portfolio():
    print("  (Using mock 4-asset data -- swap in real data via stock_market/live_quotes.py)")
    import numpy as np
    mean_returns = np.array([0.08, 0.12, 0.10, 0.15])
    vols = np.array([0.15, 0.25, 0.18, 0.30])
    corr = np.array([[1.0, 0.3, 0.2, 0.1], [0.3, 1.0, 0.4, 0.2],
                      [0.2, 0.4, 1.0, 0.3], [0.1, 0.2, 0.3, 1.0]])
    cov_matrix = np.outer(vols, vols) * corr
    labels = ["Asset A", "Asset B", "Asset C", "Asset D"]
    result = portfolio_optimization.classical_min_variance(mean_returns, cov_matrix)
    return {"labels": labels, "vols": list(vols), "returns": list(mean_returns),
            "weights": list(result["weights"]), "corr": corr}


def generate_portfolio(data, color_mode):
    return [
        ("Scatter Plot (Risk vs Return)", charts.scatter_plot(
            data["vols"], data["returns"], data["labels"], "Individual Assets: Risk vs Return",
            "Volatility", "Expected Return", color_mode=color_mode, filename=f"portfolio_scatter_{color_mode}.png")),
        ("Bar Chart (Optimal Weights)", charts.bar_chart(
            data["labels"], data["weights"], "Optimal Portfolio Weights", "Weight",
            color_mode=color_mode, filename=f"portfolio_weights_{color_mode}.png")),
        ("Network Diagram (Correlation)", charts.network_diagram(
            data["labels"], data["corr"], "Asset Correlation Network",
            color_mode=color_mode, filename=f"portfolio_network_{color_mode}.png")),
    ]


def collect_risk_stats():
    n = _prompt_int("Number of scenarios")
    rets, probs = [], []
    for i in range(n):
        rets.append(_prompt_float(f"  Scenario {i+1} return"))
        probs.append(_prompt_float(f"  Scenario {i+1} probability"))
    import numpy as np
    rng = np.random.default_rng(42)
    er = risk_stats.expected_return(rets, probs)
    sd = risk_stats.std_dev(rets, probs)
    return {"simulated": list(rng.normal(er, sd, 1000)), "expected_return": er, "std_dev": sd}


def generate_risk_stats(data, color_mode):
    sim = data["simulated"]
    return [
        ("Histogram", charts.histogram(sim, "Simulated Return Distribution", "Return",
                                        color_mode=color_mode, filename=f"risk_histogram_{color_mode}.png")),
        ("Density Plot (KDE)", charts.density_plot(sim, "Return Density", "Return",
                                                     color_mode=color_mode, filename=f"risk_density_{color_mode}.png")),
        ("Cumulative Distribution", charts.cumulative_distribution_plot(
            sim, "Cumulative Return Distribution", "Return",
            color_mode=color_mode, filename=f"risk_cdf_{color_mode}.png")),
    ]


def collect_net_worth():
    n_assets = _prompt_int("Number of asset categories")
    assets = {}
    for _ in range(n_assets):
        name = _prompt_str("    Asset name")
        assets[name] = _prompt_float("    Value")
    n_liab = _prompt_int("Number of liability categories")
    liabilities = {}
    for _ in range(n_liab):
        name = _prompt_str("    Liability name")
        liabilities[name] = _prompt_float("    Value")
    return {"assets": assets, "liabilities": liabilities}


def generate_net_worth(data, color_mode):
    assets, liabilities = data["assets"], data["liabilities"]
    return [
        ("Bar Chart", charts.bar_chart(
            list(assets.keys()) + list(liabilities.keys()),
            list(assets.values()) + [-v for v in liabilities.values()],
            "Assets vs. Liabilities", "$", color_mode=color_mode, filename=f"networth_bar_{color_mode}.png")),
    ]


def collect_financial_health():
    monthly_debt = _prompt_float("Total monthly debt payments")
    gross_income = _prompt_float("Gross monthly income")
    monthly_expenses = _prompt_float("Monthly essential expenses")
    current_emergency_savings = _prompt_float("Current emergency savings")
    monthly_savings = _prompt_float("Monthly savings amount")

    dti = debt_to_income.dti_ratio(monthly_debt, gross_income)["dti_ratio"]
    ef_months = emergency_fund.months_covered_by_current_savings(current_emergency_savings, monthly_expenses)
    savings_rate = monthly_savings / gross_income if gross_income else 0
    scores = [
        max(0, min(100, (1 - dti / 0.5) * 100)),
        max(0, min(100, (ef_months / 6) * 100)),
        max(0, min(100, (savings_rate / 0.30) * 100)),
    ]
    return {"dti": dti, "ef_months": ef_months, "savings_rate": savings_rate, "scores": scores}


def generate_financial_health(data, color_mode):
    categories = ["Low Debt (DTI)", "Emergency Fund", "Savings Rate"]
    outputs = [
        ("Radar Chart", charts.radar_chart(categories, {"You": data["scores"]}, "Financial Health Profile",
                                            color_mode=color_mode, filename=f"health_radar_{color_mode}.png")),
    ]
    # The table is always rendered in a status-color style; "redgreen" just means
    # we show it (it's already inherently color-coded by health status).
    outputs.append(("Color-Coded Table", tables.color_coded_metric_table(
        {"DTI Ratio": data["dti"], "Emergency Fund (months)": data["ef_months"],
         "Savings Rate": data["savings_rate"]},
        {"DTI Ratio": (0.36, 0.43, False), "Emergency Fund (months)": (6, 3, True),
         "Savings Rate": (0.20, 0.10, True)},
        title="Financial Health Scorecard", filename=f"health_table_{color_mode}.png")))
    return outputs


def collect_bonds():
    face = _prompt_float("Face Value")
    coupon_rate = _prompt_float("Coupon Rate (e.g. 0.0625)")
    center_ytm = _prompt_float("Current YTM (e.g. 0.055)")
    n = _prompt_float("Years to maturity")
    # Price sensitivity: how price changes as YTM moves around the current rate
    ytms = [center_ytm + delta for delta in [-0.02, -0.01, -0.005, 0, 0.005, 0.01, 0.02]]
    prices = [bonds.bond_price(face, coupon_rate, y, n) for y in ytms]
    current_price = bonds.bond_price(face, coupon_rate, center_ytm, n)
    return {"ytms": ytms, "prices": prices, "current_price": current_price, "face": face,
            "coupon_rate": coupon_rate, "center_ytm": center_ytm, "n": n}


def generate_bonds(data, color_mode):
    return [
        ("Line Trend (Price vs. Yield)", charts.line_trend_chart(
            data["ytms"], {"Bond Price": data["prices"]}, "Bond Price Sensitivity to Yield",
            "YTM", "Price ($)", color_mode=color_mode, filename=f"bond_sensitivity_{color_mode}.png")),
        ("Transparent Table", tables.transparent_table(
            ["Metric", "Value"],
            [["Face Value", f"${data['face']:,.2f}"], ["Coupon Rate", f"{data['coupon_rate']:.4f}"],
             ["Current YTM", f"{data['center_ytm']:.4f}"], ["Price", f"${data['current_price']:,.2f}"]],
            title="Bond Summary", color_mode=color_mode, filename=f"bond_table_{color_mode}.png")),
    ]


def collect_capital_budgeting():
    initial = _prompt_float("Initial investment (negative, e.g. -350)")
    cf = _prompt_float("Annual cash flow")
    n = _prompt_int("Number of years")
    rate = _prompt_float("Discount rate (e.g. 0.08)")
    cash_flows = [initial] + [cf] * n
    npv = capital_budgeting.npv(rate, cash_flows)
    irr = capital_budgeting.irr(cash_flows)
    return {"cash_flows": cash_flows, "npv": npv, "irr": irr, "years": list(range(n + 1))}


def generate_capital_budgeting(data, color_mode):
    return [
        ("Bar Chart (Cash Flows by Year)", charts.bar_chart(
            [str(y) for y in data["years"]], data["cash_flows"], "Project Cash Flows", "$",
            color_mode=color_mode, filename=f"capbud_bar_{color_mode}.png")),
        ("Waterfall Chart", charts.waterfall_chart(
            [str(y) for y in data["years"]], data["cash_flows"], "Cash Flow Build-Up",
            color_mode=color_mode, filename=f"capbud_waterfall_{color_mode}.png")),
        ("Transparent Table", tables.transparent_table(
            ["Metric", "Value"], [["NPV", f"${data['npv']:,.2f}"], ["IRR", f"{data['irr']:.4f}"]],
            title="Capital Budgeting Summary", color_mode=color_mode, filename=f"capbud_table_{color_mode}.png")),
    ]


def collect_dcf():
    n = _prompt_int("Number of forecast years")
    fcfs = [_prompt_float(f"  Year {i+1} FCF ($M)") for i in range(n)]
    discount_rate = _prompt_float("Discount rate / WACC")
    terminal_growth = _prompt_float("Terminal growth rate")
    shares = _prompt_float("Shares outstanding (M)")
    net_debt = _prompt_float("Net debt ($M)")
    result = dcf.dcf_valuation(fcfs, discount_rate, terminal_growth, shares, net_debt)
    return {"fcfs": fcfs, "years": list(range(1, n + 1)), "result": result}


def generate_dcf(data, color_mode):
    result = data["result"]
    return [
        ("Line Trend (Projected FCFs)", charts.line_trend_chart(
            data["years"], {"Free Cash Flow": data["fcfs"]}, "Projected Free Cash Flows", "Year", "$M",
            color_mode=color_mode, filename=f"dcf_line_{color_mode}.png")),
        ("Waterfall Chart (Value Bridge)", charts.waterfall_chart(
            ["PV of FCFs", "PV of Terminal Value", "Net Debt"],
            [result["pv_of_forecast_fcfs"], result["pv_of_terminal_value"], -abs(result["enterprise_value"] - result["equity_value"])],
            "Enterprise Value to Equity Value Bridge", color_mode=color_mode, filename=f"dcf_waterfall_{color_mode}.png")),
        ("Transparent Table", tables.transparent_table(
            ["Metric", "Value"],
            [["Enterprise Value", f"${result['enterprise_value']:,.2f}M"],
             ["Equity Value", f"${result['equity_value']:,.2f}M"],
             ["Implied Share Price", f"${result['implied_share_price']:,.2f}"]],
            title="DCF Valuation Summary", color_mode=color_mode, filename=f"dcf_table_{color_mode}.png")),
    ]


def collect_real_estate():
    price = _prompt_float("Purchase price")
    down_pct = _prompt_float("Down payment % (e.g. 0.20)")
    closing = _prompt_float("Closing costs")
    rate = _prompt_float("Mortgage rate")
    years = _prompt_float("Loan term (years)")
    gross_rent = _prompt_float("Gross annual rental income")
    vacancy = _prompt_float("Vacancy rate")
    opex = _prompt_float("Annual operating expenses")
    result = real_estate.rental_property_summary(price, down_pct, closing, rate, years, gross_rent, vacancy, opex)
    return {"result": result}


def generate_real_estate(data, color_mode):
    result = data["result"]
    return [
        ("Bar Chart (Income vs. Expenses)", charts.bar_chart(
            ["NOI", "Mortgage Payments", "Cash Flow"],
            [result["noi"], -result["annual_mortgage_payments"], result["annual_cash_flow"]],
            "Rental Property Cash Flow", "$", color_mode=color_mode, filename=f"realestate_bar_{color_mode}.png")),
        ("Transparent Table", tables.transparent_table(
            ["Metric", "Value"],
            [["Cap Rate", f"{result['cap_rate']:.4f}"], ["Cash-on-Cash Return", f"{result['cash_on_cash_return']:.4f}"],
             ["Annual Cash Flow", f"${result['annual_cash_flow']:,.2f}"]],
            title="Rental Property Summary", color_mode=color_mode, filename=f"realestate_table_{color_mode}.png")),
    ]


def collect_savings_goal():
    goal = _prompt_float("Goal amount")
    months = _prompt_int("Months until needed")
    ret = _prompt_float("Expected annual return (0 if savings account)")
    current = _prompt_float("Current savings toward this goal")
    monthly = savings_goal.monthly_savings_needed(goal, months, ret, current)
    balances = [current]
    r = ret / 12
    for _ in range(months):
        balances.append(balances[-1] * (1 + r) + monthly)
    return {"months_range": list(range(months + 1)), "balances": balances, "goal": goal, "monthly": monthly}


def generate_savings_goal(data, color_mode):
    return [
        ("Line Trend Chart", charts.line_trend_chart(
            data["months_range"], {"Balance": data["balances"]}, "Savings Growth Toward Goal", "Month", "$",
            color_mode=color_mode, filename=f"savingsgoal_line_{color_mode}.png")),
        ("Transparent Table", tables.transparent_table(
            ["Metric", "Value"], [["Goal", f"${data['goal']:,.2f}"], ["Monthly Savings Needed", f"${data['monthly']:,.2f}"]],
            title="Savings Goal Summary", color_mode=color_mode, filename=f"savingsgoal_table_{color_mode}.png")),
    ]


def collect_traditional_vs_roth():
    contribution = _prompt_float("Annual contribution")
    years = _prompt_float("Years until retirement")
    ret = _prompt_float("Expected annual return")
    current_tax = _prompt_float("Current tax rate")
    retirement_tax = _prompt_float("Assumed retirement tax rate")
    result = traditional_vs_roth.compare_traditional_vs_roth(contribution, years, ret, current_tax, retirement_tax)
    return {"result": result}


def generate_traditional_vs_roth(data, color_mode):
    result = data["result"]
    return [
        ("Bar Chart", charts.bar_chart(
            ["Traditional", "Roth"], [result["traditional_after_tax_value"], result["roth_after_tax_value"]],
            "Traditional vs. Roth After-Tax Value", "$", color_mode=color_mode,
            filename=f"tradroth_bar_{color_mode}.png")),
        ("Transparent Table", tables.head_to_head_table(
            "Traditional", "Roth", {"After-Tax Value": (result["traditional_after_tax_value"], result["roth_after_tax_value"])},
            title="Traditional vs. Roth", color_mode=color_mode, filename=f"tradroth_table_{color_mode}.png")),
    ]


def collect_insurance_needs():
    debt = _prompt_float("Non-mortgage debt")
    income = _prompt_float("Annual income")
    years = _prompt_float("Years of income replacement")
    mortgage = _prompt_float("Remaining mortgage balance")
    education = _prompt_float("Future education costs")
    result = insurance_needs.dime_method(debt, income, years, mortgage, education)
    return {"result": result}


def generate_insurance_needs(data, color_mode):
    result = data["result"]
    return [
        ("Waterfall Chart", charts.waterfall_chart(
            ["Debt", "Income Replacement", "Mortgage", "Education"],
            [result["debt"], result["income_replacement"], result["mortgage"], result["education"]],
            "DIME Coverage Build-Up", color_mode=color_mode, filename=f"insurance_waterfall_{color_mode}.png")),
        ("Transparent Table", tables.transparent_table(
            ["Metric", "Value"], [["Total Coverage Need", f"${result['total_coverage_need']:,.2f}"]],
            title="Life Insurance Needs", color_mode=color_mode, filename=f"insurance_table_{color_mode}.png")),
    ]


def collect_tvm():
    pv = _prompt_float("Present value")
    r = _prompt_float("Annual rate (e.g. 0.06)")
    max_n = _prompt_int("Show growth up to how many years")
    years = list(range(0, max_n + 1))
    fvs = [tvm.fv_lump_sum(pv, r, n) for n in years]
    return {"years": years, "fvs": fvs, "pv": pv, "r": r}


def generate_tvm(data, color_mode):
    return [
        ("Line Trend Chart", charts.line_trend_chart(
            data["years"], {"Future Value": data["fvs"]}, "Future Value Growth", "Year", "$",
            color_mode=color_mode, filename=f"tvm_line_{color_mode}.png")),
        ("Transparent Table", tables.transparent_table(
            ["Metric", "Value"], [["Present Value", f"${data['pv']:,.2f}"], ["Rate", f"{data['r']:.4f}"],
                                   ["Final FV", f"${data['fvs'][-1]:,.2f}"]],
            title="TVM Summary", color_mode=color_mode, filename=f"tvm_table_{color_mode}.png")),
    ]


def collect_options_payoff():
    option_type = "call" if input("  Call or Put? (call/put): ").strip().lower() == "call" else "put"
    position = "long" if input("  Long or Short? (long/short): ").strip().lower() == "long" else "short"
    strike = _prompt_float("Strike price")
    spot = _prompt_float("Spot price at expiration")
    premium = _prompt_float("Premium")
    if option_type == "call" and position == "long":
        profit = options.long_call_profit(strike, spot, premium)
    elif option_type == "call":
        profit = options.short_call_profit(strike, spot, premium)
    elif position == "long":
        profit = options.long_put_profit(strike, spot, premium)
    else:
        profit = options.short_put_profit(strike, spot, premium)
    return {"strike": strike, "premium": premium, "option_type": option_type, "position": position, "profit": profit}


def generate_options_payoff(data, color_mode):
    return [
        ("Payoff Diagram", charts.plot_option_payoff(
            data["strike"], data["premium"], data["option_type"], data["position"],
            filename=f"options_payoff_{color_mode}.png")),
        ("Transparent Table", tables.transparent_table(
            ["Metric", "Value"], [["Strike", f"${data['strike']:,.2f}"], ["Premium", f"${data['premium']:,.2f}"],
                                   ["Profit", f"${data['profit']:,.2f}"]],
            title="Options Payoff Summary", color_mode=color_mode, filename=f"options_table_{color_mode}.png")),
    ]


def collect_taxes():
    income = _prompt_float("Taxable income")
    brackets = [(11600, 0.10), (47150, 0.12), (100525, 0.22), (191950, 0.24),
                (243725, 0.32), (609350, 0.35), (float("inf"), 0.37)]
    result = taxes.progressive_tax(income, brackets)
    labels = [f"{b['rate']:.0%} bracket" for b in result["breakdown"]]
    values = [b["tax"] for b in result["breakdown"]]
    return {"labels": labels, "values": values, "total_tax": result["total_tax"],
            "effective_rate": result["effective_rate"]}


def generate_taxes(data, color_mode):
    return [
        ("Bar Chart (Tax by Bracket)", charts.bar_chart(
            data["labels"], data["values"], "Tax Owed by Bracket", "$",
            color_mode=color_mode, filename=f"taxes_bar_{color_mode}.png")),
        ("Transparent Table", tables.transparent_table(
            ["Metric", "Value"], [["Total Tax", f"${data['total_tax']:,.2f}"],
                                   ["Effective Rate", f"{data['effective_rate']:.4f}"]],
            title="Tax Summary", color_mode=color_mode, filename=f"taxes_table_{color_mode}.png")),
    ]


def collect_option_pricing():
    spot = _prompt_float("Spot price")
    strike = _prompt_float("Strike price")
    r = _prompt_float("Risk-free rate")
    sigma = _prompt_float("Volatility")
    t = _prompt_float("Time to expiration (years)")
    bs = option_pricing.black_scholes_call(spot, strike, r, sigma, t)
    mc = option_pricing.monte_carlo_call(spot, strike, r, sigma, t)
    return {"bs_price": bs, "mc_price": mc["price"], "mc_std_error": mc["std_error"]}


def generate_option_pricing(data, color_mode):
    return [
        ("Bar Chart (Method Comparison)", charts.bar_chart(
            ["Black-Scholes", "Monte Carlo"], [data["bs_price"], data["mc_price"]],
            "Option Price: Black-Scholes vs. Monte Carlo", "$",
            color_mode=color_mode, filename=f"optprice_bar_{color_mode}.png")),
        ("Transparent Table", tables.head_to_head_table(
            "Black-Scholes", "Monte Carlo", {"Price": (data["bs_price"], data["mc_price"])},
            title="Option Pricing Comparison", color_mode=color_mode, filename=f"optprice_table_{color_mode}.png")),
    ]


def collect_risk_analysis():
    import numpy as np
    rng = np.random.default_rng(42)
    daily_returns = rng.normal(loc=0.0005, scale=0.015, size=1000)
    conf = _prompt_float("Confidence level (e.g. 0.95)")
    var = risk_analysis.historical_var(daily_returns, conf)
    cvar = risk_analysis.historical_cvar(daily_returns, conf)
    return {"returns": list(daily_returns), "var": var, "cvar": cvar, "conf": conf}


def generate_risk_analysis(data, color_mode):
    return [
        ("Histogram", charts.histogram(data["returns"], "Return Distribution (VaR/CVaR)", "Daily Return",
                                        color_mode=color_mode, filename=f"riskanalysis_hist_{color_mode}.png")),
        ("Transparent Table", tables.transparent_table(
            ["Metric", "Value"], [[f"VaR ({data['conf']:.0%})", f"{data['var']:.4f}"],
                                   [f"CVaR ({data['conf']:.0%})", f"{data['cvar']:.4f}"]],
            title="Risk Analysis Summary", color_mode=color_mode, filename=f"riskanalysis_table_{color_mode}.png")),
    ]


def collect_performance_metrics():
    import numpy as np
    rng = np.random.default_rng(42)
    daily_returns = rng.normal(loc=0.0006, scale=0.012, size=252)
    rf = _prompt_float("Risk-free rate")
    sharpe = performance_metrics.sharpe_ratio(daily_returns, rf)
    sortino = performance_metrics.sortino_ratio(daily_returns, rf)
    return {"sharpe": sharpe, "sortino": sortino}


def generate_performance_metrics(data, color_mode):
    return [
        ("Bar Chart", charts.bar_chart(
            ["Sharpe Ratio", "Sortino Ratio"], [data["sharpe"], data["sortino"]],
            "Risk-Adjusted Performance", "Ratio", color_mode=color_mode,
            filename=f"perfmetrics_bar_{color_mode}.png")),
    ]


def collect_loan_amortization():
    principal = _prompt_float("Loan amount")
    rate = _prompt_float("Annual interest rate")
    years = _prompt_float("Loan term (years)")
    schedule = loan_amortization.amortization_schedule(principal, rate, years)
    pmt = loan_amortization.monthly_payment(principal, rate, years)
    total_interest = loan_amortization.total_interest_paid(principal, rate, years)
    return {"schedule": schedule, "payment": pmt, "total_interest": total_interest}


def generate_loan_amortization(data, color_mode):
    schedule = data["schedule"]
    months = [row["month"] for row in schedule]
    return [
        ("Line Trend (Balance)", charts.plot_amortization_balance(schedule, filename=f"loan_balance_{color_mode}.png")),
        ("Combo Chart (Interest vs Principal)", charts.combo_chart(
            [str(m) for m in months[::12]], [schedule[i]["interest"] for i in range(0, len(schedule), 12)],
            [schedule[i]["principal"] for i in range(0, len(schedule), 12)],
            "Interest vs. Principal by Year", "Interest", "Principal",
            color_mode=color_mode, filename=f"loan_combo_{color_mode}.png")),
        ("Transparent Table", tables.transparent_table(
            ["Metric", "Value"], [["Monthly Payment", f"${data['payment']:,.2f}"],
                                   ["Total Interest", f"${data['total_interest']:,.2f}"]],
            title="Loan Summary", color_mode=color_mode, filename=f"loan_table_{color_mode}.png")),
    ]


def collect_asset_allocation():
    total_score = 0
    for q in asset_allocation_questionnaire.QUESTIONS:
        print(f"  {q['prompt']}")
        for i, (text, _) in enumerate(q["options"]):
            print(f"    {i+1}) {text}")
        idx = int(input("  Choose: ").strip()) - 1
        total_score += q["options"][idx][1]
    result = asset_allocation_questionnaire.score_to_portfolio(total_score)
    return {"result": result}


def generate_asset_allocation(data, color_mode):
    result = data["result"]
    labels = list(result["allocation"].keys())
    values = [v * 100 for v in result["allocation"].values()]
    return [
        ("Radar Chart", charts.radar_chart(labels, {result["risk_profile"]: values}, "Model Portfolio Allocation",
                                            color_mode=color_mode, filename=f"assetalloc_radar_{color_mode}.png")),
        ("Bar Chart", charts.bar_chart(labels, values, f"{result['risk_profile']} Allocation", "%",
                                        color_mode=color_mode, filename=f"assetalloc_bar_{color_mode}.png")),
    ]


def collect_fundamental_ratios():
    price = _prompt_float("Price per share")
    eps = _prompt_float("EPS")
    bvps = _prompt_float("Book value per share")
    rev_ps = _prompt_float("Revenue per share")
    result = ratios.valuation_ratios(price, eps, bvps, rev_ps)
    return {"result": result}


def generate_fundamental_ratios(data, color_mode):
    result = data["result"]
    labels = list(result.keys())
    values = [v if v is not None else 0 for v in result.values()]
    return [
        ("Bar Chart", charts.bar_chart(labels, values, "Valuation Ratios", "Multiple",
                                        color_mode=color_mode, filename=f"ratios_bar_{color_mode}.png")),
    ]


def collect_quick_health_table():
    """DTI + Emergency Fund as a compact combined table (both are single-number metrics)."""
    monthly_debt = _prompt_float("Total monthly debt payments")
    gross_income = _prompt_float("Gross monthly income")
    monthly_expenses = _prompt_float("Monthly essential expenses")
    current_savings = _prompt_float("Current emergency savings")
    dti = debt_to_income.dti_ratio(monthly_debt, gross_income)
    ef_target = emergency_fund.emergency_fund_target(monthly_expenses)
    ef_months = emergency_fund.months_covered_by_current_savings(current_savings, monthly_expenses)
    return {"dti": dti["dti_ratio"], "ef_target": ef_target, "ef_months": ef_months}


def generate_quick_health_table(data, color_mode):
    return [
        ("Color-Coded Table", tables.color_coded_metric_table(
            {"DTI Ratio": data["dti"], "Emergency Fund (months)": data["ef_months"]},
            {"DTI Ratio": (0.36, 0.43, False), "Emergency Fund (months)": (6, 3, True)},
            title="DTI & Emergency Fund", filename=f"quickhealth_table_{color_mode}.png")),
    ]


def collect_sequence_of_returns():
    starting_balance = _prompt_float("Starting retirement balance")
    withdrawal = _prompt_float("Fixed annual withdrawal")
    returns = [-0.20, -0.10, 0.08, 0.12, 0.10, 0.09, 0.07, 0.11, 0.06, 0.08]
    result = sequence_of_returns.compare_forward_vs_reverse_sequence(starting_balance, returns, withdrawal)
    return {"forward": result["forward_order"]["balances"], "reversed": result["reversed_order"]["balances"]}


def generate_sequence_of_returns(data, color_mode):
    return [
        ("Line Trend (Forward vs Reversed)", charts.plot_sequence_of_returns(
            data["forward"], data["reversed"], filename=f"sequence_{color_mode}.png")),
    ]


METRICS = {
    "1": ("Budget (50/30/20)", collect_budget, generate_budget),
    "2": ("Retirement Projection", collect_retirement, generate_retirement),
    "3": ("Debt Payoff Comparison", collect_debt_payoff, generate_debt_payoff),
    "4": ("Portfolio Optimization", collect_portfolio, generate_portfolio),
    "5": ("Risk & Return Scenarios", collect_risk_stats, generate_risk_stats),
    "6": ("Net Worth", collect_net_worth, generate_net_worth),
    "7": ("Financial Health Scorecard", collect_financial_health, generate_financial_health),
    "8": ("Bond Pricing", collect_bonds, generate_bonds),
    "9": ("Capital Budgeting (NPV/IRR)", collect_capital_budgeting, generate_capital_budgeting),
    "10": ("DCF Valuation", collect_dcf, generate_dcf),
    "11": ("Rental Property Analysis", collect_real_estate, generate_real_estate),
    "12": ("Savings Goal", collect_savings_goal, generate_savings_goal),
    "13": ("Traditional vs. Roth", collect_traditional_vs_roth, generate_traditional_vs_roth),
    "14": ("Life Insurance Needs (DIME)", collect_insurance_needs, generate_insurance_needs),
    "15": ("Time Value of Money", collect_tvm, generate_tvm),
    "16": ("Options Payoff", collect_options_payoff, generate_options_payoff),
    "17": ("Progressive Tax", collect_taxes, generate_taxes),
    "18": ("Option Pricing (BS vs MC)", collect_option_pricing, generate_option_pricing),
    "19": ("Risk Analysis (VaR/CVaR)", collect_risk_analysis, generate_risk_analysis),
    "20": ("Risk-Adjusted Performance", collect_performance_metrics, generate_performance_metrics),
    "21": ("Loan Amortization", collect_loan_amortization, generate_loan_amortization),
    "22": ("Asset Allocation Questionnaire", collect_asset_allocation, generate_asset_allocation),
    "23": ("Fundamental Ratios", collect_fundamental_ratios, generate_fundamental_ratios),
    "24": ("DTI & Emergency Fund", collect_quick_health_table, generate_quick_health_table),
    "25": ("Sequence-of-Returns Risk", collect_sequence_of_returns, generate_sequence_of_returns),
}


def _safe_filename(text: str) -> str:
    import re
    return re.sub(r"[^a-zA-Z0-9_]+", "_", text.strip().lower()).strip("_")


def _get_price_series(ticker: str, days: int = 180):
    """
    Tries real yfinance data; falls back to a clearly-labeled simulated
    series if there's no internet access (e.g. in a sandboxed environment).
    Returns (prices: pandas.Series, is_real: bool).

    Note: yfinance doesn't always raise a catchable exception when the
    network is blocked -- it can silently return a DataFrame full of NaN
    instead. We explicitly check for that, not just for an empty result.
    """
    import pandas as pd
    try:
        from stock_market import live_quotes
        history = live_quotes.get_price_history(ticker, period=f"{max(days // 21, 1)}mo")
        if history is None or history.empty:
            raise ValueError("empty history")
        prices = history["Close"]
        if hasattr(prices, "iloc") and prices.ndim > 1:
            prices = prices.iloc[:, 0]
        if prices.isna().all() or prices.dropna().empty:
            raise ValueError("price data is all NaN -- likely a blocked/failed network request")
        return prices, True
    except Exception:
        import numpy as np
        rng = np.random.default_rng(abs(hash(ticker)) % (2**32))
        prices = pd.Series(100 * np.cumprod(1 + rng.normal(0.0004, 0.016, days)))
        return prices, False


def collect_stock_trend():
    ticker = _prompt_str("Ticker (e.g. AAPL)")
    days = _prompt_int("Days of history to analyze (e.g. 180)")
    prices, is_real = _get_price_series(ticker, days)
    sma = trend_analysis.simple_moving_average(prices, window=20)
    bands = trend_analysis.bollinger_bands(prices, window=20)
    rsi = trend_analysis.relative_strength_index(prices, window=14)
    returns = trend_analysis.daily_returns(prices)
    vol = trend_analysis.volatility(prices)
    if not is_real:
        print("  NOTE: could not reach Yahoo Finance (no internet access here) -- "
              "using a simulated price series for demonstration. Run this locally "
              "with internet access for real data.")
    return {"ticker": ticker, "prices": list(prices), "sma": list(sma), "upper": list(bands["upper"]),
            "lower": list(bands["lower"]), "rsi": list(rsi.dropna()), "returns": list(returns),
            "volatility": vol, "is_real": is_real}


def generate_stock_trend(data, color_mode):
    x = list(range(len(data["prices"])))
    outputs = [
        ("Line Trend + Bollinger Bands", charts.line_trend_chart(
            x, {"Price": data["prices"], "SMA(20)": data["sma"], "Upper Band": data["upper"],
                "Lower Band": data["lower"]},
            f"{data['ticker']} Price with Trendlines", "Day", "$", filled=False,
            color_mode=color_mode, filename=f"stock_trend_{color_mode}.png")),
        ("Momentum Chart", charts.momentum_chart(
            x, data["prices"], f"{data['ticker']} Price Momentum", "$",
            color_mode=color_mode, filename=f"stock_momentum_{color_mode}.png")),
        ("Line Trend (RSI)", charts.line_trend_chart(
            list(range(len(data["rsi"]))), {"RSI": data["rsi"]}, f"{data['ticker']} RSI (14-day)",
            "Day", "RSI", color_mode=color_mode, filename=f"stock_rsi_{color_mode}.png")),
        ("Histogram (Daily Returns)", charts.histogram(
            data["returns"], f"{data['ticker']} Daily Return Distribution", "Return",
            color_mode=color_mode, filename=f"stock_returns_hist_{color_mode}.png")),
        ("Transparent Table", tables.transparent_table(
            ["Metric", "Value"], [["Ticker", data["ticker"]], ["Annualized Volatility", f"{data['volatility']:.4f}"],
                                   ["Data Source", "Live (yfinance)" if data["is_real"] else "Simulated (no internet)"]],
            title="Stock Summary", color_mode=color_mode, filename=f"stock_table_{color_mode}.png")),
    ]
    return outputs


def collect_stock_comparison():
    import pandas as pd
    n = _prompt_int("Number of tickers to compare")
    tickers = [_prompt_str(f"  Ticker {i+1}") for i in range(n)]
    price_data = {}
    any_real = False
    for t in tickers:
        prices, is_real = _get_price_series(t, 180)
        price_data[t] = list(prices)
        any_real = any_real or is_real
    if not any_real:
        print("  NOTE: using simulated price data (no internet access here) -- run locally for real data.")

    min_len = min(len(v) for v in price_data.values())
    df = pd.DataFrame({t: v[:min_len] for t, v in price_data.items()})
    returns_df = df.pct_change().dropna()
    corr = returns_df.corr().values
    avg_returns = returns_df.mean().values * 252
    vols = returns_df.std().values * (252 ** 0.5)
    return {"tickers": tickers, "price_data": price_data, "corr": corr,
            "avg_returns": list(avg_returns), "vols": list(vols)}


def generate_stock_comparison(data, color_mode):
    tickers = data["tickers"]
    return [
        ("Scatter Plot (Risk vs Return)", charts.scatter_plot(
            data["vols"], data["avg_returns"], tickers, "Stock Comparison: Risk vs Return",
            "Annualized Volatility", "Annualized Return", color_mode=color_mode,
            filename=f"stockcompare_scatter_{color_mode}.png")),
        ("Network Diagram (Correlation)", charts.network_diagram(
            tickers, data["corr"], "Return Correlation Network", threshold=0.0,
            color_mode=color_mode, filename=f"stockcompare_network_{color_mode}.png")),
        ("Small Multiples (Price Trends)", charts.small_multiples(
            list(range(min(len(v) for v in data["price_data"].values()))),
            {t: v[:min(len(vv) for vv in data["price_data"].values())] for t, v in data["price_data"].items()},
            "Price Trends", color_mode=color_mode, filename=f"stockcompare_multiples_{color_mode}.png")),
        ("Box Plot (Return Spread)", charts.box_plot(
            {t: list(__import__("pandas").Series(v).pct_change().dropna()) for t, v in data["price_data"].items()},
            "Daily Return Spread by Stock", "Return", color_mode=color_mode,
            filename=f"stockcompare_box_{color_mode}.png")),
    ]


METRICS["26"] = ("Stock Trend Analysis", collect_stock_trend, generate_stock_trend)
METRICS["27"] = ("Stock Comparison (Multi-Ticker)", collect_stock_comparison, generate_stock_comparison)


def _show_metric_menu():
    print("\n  Choose a metric:")
    for key, (name, _, _) in METRICS.items():
        print(f"    {key}) {name}")
    return input("  Metric: ").strip()


def _run_metric():
    """Collects inputs ONCE, generates the default-color visualizations, and
    keeps the raw data around so color mode can be switched without re-asking."""
    key = _show_metric_menu()
    if key not in METRICS:
        print("  Invalid metric.")
        return None
    name, collect_fn, generate_fn = METRICS[key]
    print(f"\n-- {name} --")
    data = collect_fn()
    outputs = generate_fn(data, "default")
    print(f"\n  Generated {len(outputs)} visualization(s):")
    for i, (label, path) in enumerate(outputs, 1):
        print(f"    {i}) {label} -> {path}")
    return {"metric_name": name, "data": data, "generate_fn": generate_fn, "outputs": outputs}


def run_studio():
    print("\n==========================================================")
    print("  VISUALIZATION STUDIO")
    print("==========================================================")
    print("  1) Generate visualizations for ONE metric")
    print("  2) Build a cross-metric dashboard (pick visuals from several metrics)")
    choice = input("  Choose: ").strip()

    if choice == "1":
        result = _run_metric()
        if result:
            _post_generation_menu(result)

    elif choice == "2":
        cart = []  # list of dicts: {label, path, generate_fn, data, index}
        while True:
            result = _run_metric()
            if result:
                print("\n  Pick ONE visualization from this metric to add to your dashboard:")
                for i, (label, path) in enumerate(result["outputs"], 1):
                    print(f"    {i}) {label}")
                idx = int(input("  Choose: ").strip()) - 1
                label, path = result["outputs"][idx]
                cart.append({"label": f"{result['metric_name']}: {label}", "path": path,
                             "generate_fn": result["generate_fn"], "data": result["data"], "index": idx})
                print(f"  Added. Dashboard cart now has {len(cart)} item(s).")
            again = input("\n  Add another metric to the dashboard? (y/n): ").strip().lower()
            if again != "y":
                break
        if cart:
            _finalize_cross_metric_dashboard(cart)
    else:
        print("  Invalid choice.")


def _post_generation_menu(result: dict):
    metric_name, data, generate_fn = result["metric_name"], result["data"], result["generate_fn"]
    current_outputs = result["outputs"]
    current_mode = "default"
    while True:
        print(f"\n  What would you like to do with the {metric_name} visualizations ({current_mode} color)?")
        print("    1) Keep as-is (files are already saved)")
        print("    2) Combine all of these into one dashboard")
        print("    3) Switch to red-green color-coded versions (same data, no re-entry)")
        print("    4) Done")
        choice = input("  Choose: ").strip()
        if choice == "1":
            print("  All files are saved in visualizations/.")
        elif choice == "2":
            paths = [p for _, p in current_outputs]
            _finalize_dashboard(paths, f"{_safe_filename(metric_name)}_{current_mode}_dashboard.png",
                                 skip_color_prompt=True)
        elif choice == "3":
            current_mode = "redgreen" if current_mode == "default" else "default"
            current_outputs = generate_fn(data, current_mode)
            print(f"\n  Regenerated in {current_mode} color:")
            for i, (label, path) in enumerate(current_outputs, 1):
                print(f"    {i}) {label} -> {path}")
        elif choice == "4":
            break
        else:
            print("  Invalid choice.")


def _finalize_cross_metric_dashboard(cart: list[dict]):
    color_choice = input("  Regular color or red-green color-coded dashboard? (regular/redgreen): ").strip().lower()
    title = input("  Dashboard title: ").strip() or "Cross-Metric Dashboard"

    if color_choice == "redgreen":
        paths = []
        for item in cart:
            outputs = item["generate_fn"](item["data"], "redgreen")
            paths.append(outputs[item["index"]][1])
    else:
        paths = [item["path"] for item in cart]

    path = dashboard.build_dashboard(paths, title=title, filename="cross_metric_dashboard.png")
    print(f"\n  Dashboard saved to: {path}")


def _finalize_dashboard(paths: list[str], filename: str, skip_color_prompt: bool = False):
    title = input("  Dashboard title: ").strip() or "Dashboard"
    path = dashboard.build_dashboard(paths, title=title, filename=filename)
    print(f"\n  Dashboard saved to: {path}")


if __name__ == "__main__":
    run_studio()
