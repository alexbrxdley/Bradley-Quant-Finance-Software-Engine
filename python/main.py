"""
Bradley Quant -- interactive CLI.

Run from the project root with:  python python/main.py
(or just  .\\bradley.bat  on Windows)
"""
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from classical import tvm, bonds, capital_budgeting, options, taxes, risk_stats
from quant import portfolio_optimization, option_pricing, risk_analysis, performance_metrics
from personal import (
    retirement_planning, loan_amortization, debt_payoff, net_worth, asset_allocation_questionnaire,
    budgeting, emergency_fund, savings_goal, traditional_vs_roth, sequence_of_returns,
    insurance_needs, debt_to_income, disclaimer,
)
from valuation import dcf, ratios
from real_estate import real_estate
from visuals import charts, studio, tables


MENU = """
==========================================================

       Bradley Quant Finance Software Engine
                  Created by Alex Bradley

==========================================================

CLASSICAL FINANCE
1) Time Value of Money calculator
2) Bond pricing / YTM
3) Capital budgeting (NPV / IRR)
4) Options payoff calculator (chart)
5) Progressive tax calculator
6) Risk & portfolio statistics

QUANT FINANCE (classical vs. quantum-inspired)
7) Portfolio optimization (Markowitz) (chart)
8) Option pricing (Black-Scholes vs. Monte Carlo)
9) Risk analysis (VaR / CVaR)
10) Risk-adjusted performance (Sharpe / Sortino / Treynor)

PERSONAL FINANCE & PLANNING
11) Retirement projection (401k / Roth IRA) (chart)
12) Loan / mortgage amortization (chart)
13) Debt payoff strategy (Avalanche vs Snowball) (chart)
14) Net worth calculator
15) Asset allocation questionnaire (educational, not advice)

CORPORATE FINANCE & VALUATION
16) DCF company valuation
17) Fundamental ratio analysis

REAL ESTATE
18) Rental property investment analysis

PERSONAL FINANCE GUIDE (educational, see disclaimer)
19) Budgeting (50/30/20 rule)
20) Emergency fund calculator
21) Savings goal calculator (+ Rule of 72)
22) Traditional vs. Roth tax treatment comparison
23) Sequence-of-returns risk demo (chart)
24) Life insurance needs (DIME method)
25) Debt-to-income (DTI) ratio

VISUALIZATION STUDIO
26) Open Visualization Studio (multi-chart, dashboards, color-coding)

0) Exit

==========================================================
"""


def prompt_float(label: str) -> float:
    return float(input(f"  {label}: ").strip())


def prompt_int(label: str) -> int:
    return int(input(f"  {label}: ").strip())


def prompt_choice(label: str, options_list) -> int:
    print(f"  {label}")
    for i, (text, _) in enumerate(options_list):
        print(f"    {i+1}) {text}")
    idx = int(input("  Choose (number): ").strip()) - 1
    return options_list[idx][1]


def run_tvm():
    print("\n-- FV of a Lump Sum: FV = PV(1+r)^n --")
    pv = prompt_float("PV")
    r = prompt_float("r (ex. 0.06 for 6%)")
    n = prompt_float("n (years)")
    fv = tvm.fv_lump_sum(pv, r, n)
    print(f"  FV = {fv:,.2f}")
    path = tables.transparent_table(
        ["Metric", "Value"], [["PV", f"${pv:,.2f}"], ["Rate", f"{r:.4f}"], ["Years", f"{n:.0f}"],
                               ["Future Value", f"${fv:,.2f}"]],
        title="Time Value of Money", filename="tvm_table.png")
    print(f"  Table saved to: {path}")


def run_bonds():
    print("\n-- Coupon Bond Price --")
    face = prompt_float("Face Value")
    coupon_rate = prompt_float("Coupon Rate (ex. 0.0625)")
    ytm = prompt_float("YTM (ex. 0.055)")
    n = prompt_float("Years to maturity")
    price = bonds.bond_price(face, coupon_rate, ytm, n)
    print(f"  Price = {price:,.2f}")
    path = tables.transparent_table(
        ["Metric", "Value"], [["Face Value", f"${face:,.2f}"], ["Coupon Rate", f"{coupon_rate:.4f}"],
                               ["YTM", f"{ytm:.4f}"], ["Price", f"${price:,.2f}"]],
        title="Bond Pricing", filename="bonds_table.png")
    print(f"  Table saved to: {path}")


def run_capital_budgeting():
    print("\n-- NPV / IRR --")
    initial = prompt_float("Initial investment (enter as negative, ex. -350)")
    cf = prompt_float("Annual cash flow (equal each year)")
    n = int(prompt_float("Number of years"))
    rate = prompt_float("Discount rate (ex. 0.08)")
    cash_flows = [initial] + [cf] * n
    npv = capital_budgeting.npv(rate, cash_flows)
    irr = capital_budgeting.irr(cash_flows)
    print(f"  NPV = {npv:,.2f}")
    print(f"  IRR = {irr:.4f}")
    path = tables.transparent_table(
        ["Metric", "Value"], [["NPV", f"${npv:,.2f}"], ["IRR", f"{irr:.4f}"]],
        title="Capital Budgeting", filename="capbud_table.png")
    print(f"  Table saved to: {path}")


def run_options():
    print("\n-- Options Payoff --")
    option_type = "call" if prompt_choice("Option type:", [("Call", 0), ("Put", 1)]) == 0 else "put"
    position = "long" if prompt_choice("Position:", [("Long (buying)", 0), ("Short (writing)", 1)]) == 0 else "short"
    strike = prompt_float("Strike price")
    spot = prompt_float("Spot price at expiration")
    premium = prompt_float("Premium")

    if option_type == "call" and position == "long":
        profit = options.long_call_profit(strike, spot, premium)
    elif option_type == "call" and position == "short":
        profit = options.short_call_profit(strike, spot, premium)
    elif option_type == "put" and position == "long":
        profit = options.long_put_profit(strike, spot, premium)
    else:
        profit = options.short_put_profit(strike, spot, premium)

    print(f"  Profit = {profit:,.2f}")
    path = charts.plot_option_payoff(strike, premium, option_type, position)
    print(f"  Chart saved to: {path}")


def run_taxes():
    print("\n-- Progressive Tax Calculator (2024 single-filer brackets) --")
    income = prompt_float("Taxable income")
    brackets = [
        (11600, 0.10), (47150, 0.12), (100525, 0.22), (191950, 0.24),
        (243725, 0.32), (609350, 0.35), (float("inf"), 0.37),
    ]
    result = taxes.progressive_tax(income, brackets)
    print(f"  Total tax = {result['total_tax']:,.2f}")
    print(f"  Effective rate = {result['effective_rate']:.4f}")
    path = tables.transparent_table(
        ["Metric", "Value"], [["Taxable Income", f"${income:,.2f}"], ["Total Tax", f"${result['total_tax']:,.2f}"],
                               ["Effective Rate", f"{result['effective_rate']:.4f}"]],
        title="Progressive Tax", filename="taxes_table.png")
    print(f"  Table saved to: {path}")


def run_risk_stats():
    print("\n-- Expected Return & Std Dev from Scenarios --")
    n = int(prompt_float("Number of scenarios"))
    rets, probs = [], []
    for i in range(n):
        rets.append(prompt_float(f"  Scenario {i+1} return"))
        probs.append(prompt_float(f"  Scenario {i+1} probability"))
    er = risk_stats.expected_return(rets, probs)
    sd = risk_stats.std_dev(rets, probs)
    print(f"  Expected return = {er:.4f}")
    print(f"  Std dev = {sd:.4f}")
    path = tables.transparent_table(
        ["Metric", "Value"], [["Expected Return", f"{er:.4f}"], ["Std Dev", f"{sd:.4f}"]],
        title="Risk & Portfolio Statistics", filename="riskstats_table.png")
    print(f"  Table saved to: {path}")


def run_portfolio_opt():
    print("\n-- Classical Markowitz Efficient Frontier (using mock 4-asset data) --")
    print("  (Swap in real data via python/data/market_data.py once you have internet access)")
    import numpy as np
    mean_returns = np.array([0.08, 0.12, 0.10, 0.15])
    vols = np.array([0.15, 0.25, 0.18, 0.30])
    corr = np.array([
        [1.0, 0.3, 0.2, 0.1], [0.3, 1.0, 0.4, 0.2],
        [0.2, 0.4, 1.0, 0.3], [0.1, 0.2, 0.3, 1.0],
    ])
    cov_matrix = np.outer(vols, vols) * corr
    result = portfolio_optimization.classical_min_variance(mean_returns, cov_matrix)
    print(f"  Min-variance weights = {np.round(result['weights'], 4)}")
    print(f"  Expected return = {result['expected_return']:.4f}")
    print(f"  Volatility = {result['volatility']:.4f}")

    frontier = portfolio_optimization.efficient_frontier(mean_returns, cov_matrix)
    path = charts.plot_efficient_frontier(frontier)
    print(f"  Efficient frontier chart saved to: {path}")
    print("\n  Quantum-inspired version requires qiskit -- see README for setup.")


def run_option_pricing():
    print("\n-- Black-Scholes vs. Monte Carlo Call Price --")
    spot = prompt_float("Spot price")
    strike = prompt_float("Strike price")
    r = prompt_float("Risk-free rate (ex. 0.045)")
    sigma = prompt_float("Volatility (ex. 0.20)")
    t = prompt_float("Time to expiration (years)")
    bs = option_pricing.black_scholes_call(spot, strike, r, sigma, t)
    mc = option_pricing.monte_carlo_call(spot, strike, r, sigma, t)
    print(f"  Black-Scholes price = {bs:,.4f}")
    print(f"  Monte Carlo price   = {mc['price']:,.4f}  (+/- {mc['std_error']:.4f})")
    path = tables.head_to_head_table(
        "Black-Scholes", "Monte Carlo", {"Price": (bs, mc["price"])},
        title="Option Pricing Comparison", filename="option_pricing_table.png")
    print(f"  Table saved to: {path}")


def run_risk_analysis():
    print("\n-- VaR / CVaR (using mock daily return series) --")
    import numpy as np
    rng = np.random.default_rng(42)
    daily_returns = rng.normal(loc=0.0005, scale=0.015, size=1000)
    conf = prompt_float("Confidence level (ex. 0.95)")
    var = risk_analysis.historical_var(daily_returns, conf)
    cvar = risk_analysis.historical_cvar(daily_returns, conf)
    print(f"  Historical VaR  = {var:.4f}")
    print(f"  Historical CVaR = {cvar:.4f}")
    path = tables.transparent_table(
        ["Metric", "Value"], [[f"VaR ({conf:.0%})", f"{var:.4f}"], [f"CVaR ({conf:.0%})", f"{cvar:.4f}"]],
        title="Risk Analysis", filename="riskanalysis_table.png")
    print(f"  Table saved to: {path}")


def run_performance_metrics():
    print("\n-- Risk-Adjusted Performance (using mock daily return series) --")
    import numpy as np
    rng = np.random.default_rng(42)
    daily_returns = rng.normal(loc=0.0006, scale=0.012, size=252)
    rf = prompt_float("Risk-free rate (ex. 0.045)")
    sharpe = performance_metrics.sharpe_ratio(daily_returns, rf)
    sortino = performance_metrics.sortino_ratio(daily_returns, rf)
    print(f"  Sharpe Ratio  = {sharpe:.4f}")
    print(f"  Sortino Ratio = {sortino:.4f}")
    path = tables.transparent_table(
        ["Metric", "Value"], [["Sharpe Ratio", f"{sharpe:.4f}"], ["Sortino Ratio", f"{sortino:.4f}"]],
        title="Risk-Adjusted Performance", filename="perfmetrics_table.png")
    print(f"  Table saved to: {path}")


def run_retirement():
    print("\n-- Retirement Projection --")
    print("  (Educational projection, not personalized financial advice)")
    age = prompt_int("Current age")
    retire_age = prompt_int("Target retirement age")
    balance = prompt_float("Current retirement account balance (one-time total, not monthly)")
    annual_contribution = prompt_float("Annual contribution amount (your 401k limit)")
    match = prompt_float("Employer match, as a fraction of YOUR contribution (ex. 0.5 for 50%)")
    ret = prompt_float("Expected annual rate of return (ex. 0.07 for 7%)")

    warning = retirement_planning.check_contribution_realism(annual_contribution, age)
    if warning:
        print(f"\n  {warning}\n")

    contribution = annual_contribution / 12
    print(f"  (-> ${contribution:,.2f}/month, used in the calculation below)")

    result = retirement_planning.project_retirement_balance(age, retire_age, balance, contribution, match, ret)
    print(f"  Final balance at retirement: ${result['final_balance']:,.2f}")
    print(f"  Total contributed: ${result['total_contributed']:,.2f}")
    print(f"  Total growth from compounding: ${result['total_growth']:,.2f}")
    path = charts.plot_retirement_growth(result["yearly_balances"], age)
    print(f"  Chart saved to: {path}")


def run_loan_amortization():
    print("\n-- Loan / Mortgage Amortization --")
    principal = prompt_float("Loan amount")
    rate = prompt_float("Annual interest rate (ex. 0.065)")
    years = prompt_float("Loan term (years)")
    pmt = loan_amortization.monthly_payment(principal, rate, years)
    total_interest = loan_amortization.total_interest_paid(principal, rate, years)
    print(f"  Monthly payment = ${pmt:,.2f}")
    print(f"  Total interest paid over life of loan = ${total_interest:,.2f}")
    schedule = loan_amortization.amortization_schedule(principal, rate, years)
    path = charts.plot_amortization_balance(schedule)
    print(f"  Chart saved to: {path}")


def run_debt_payoff():
    print("\n-- Debt Payoff Strategy Comparison --")
    n = prompt_int("Number of debts")
    debts = []
    for i in range(n):
        print(f"  Debt {i+1}:")
        name = input("    Name: ").strip()
        bal = prompt_float("    Balance")
        rate = prompt_float("    Annual interest rate (ex. 0.22)")
        min_pmt = prompt_float("    Minimum monthly payment")
        debts.append({"name": name, "balance": bal, "rate": rate, "min_payment": min_pmt})
    extra = prompt_float("Extra monthly payment beyond minimums")

    avalanche = debt_payoff.simulate_payoff(debts, extra, "avalanche")
    snowball = debt_payoff.simulate_payoff(debts, extra, "snowball")
    print(f"  Avalanche: {avalanche['months_to_payoff']} months, "
          f"${avalanche['total_interest_paid']:,.2f} total interest")
    print(f"  Snowball:  {snowball['months_to_payoff']} months, "
          f"${snowball['total_interest_paid']:,.2f} total interest")
    path = charts.plot_debt_payoff_comparison(
        avalanche["months_to_payoff"], snowball["months_to_payoff"],
        avalanche["total_interest_paid"], snowball["total_interest_paid"],
    )
    print(f"  Chart saved to: {path}")


def run_net_worth():
    print("\n-- Net Worth Calculator --")
    n_assets = prompt_int("Number of asset categories")
    assets = {}
    for _ in range(n_assets):
        name = input("    Asset name: ").strip()
        assets[name] = prompt_float("    Value")
    n_liabilities = prompt_int("Number of liability categories")
    liabilities = {}
    for _ in range(n_liabilities):
        name = input("    Liability name: ").strip()
        liabilities[name] = prompt_float("    Value")
    result = net_worth.calculate_net_worth(assets, liabilities)
    print(f"  Total assets = ${result['total_assets']:,.2f}")
    print(f"  Total liabilities = ${result['total_liabilities']:,.2f}")
    print(f"  Net worth = ${result['net_worth']:,.2f}")
    rows = [[name, f"${val:,.2f}"] for name, val in assets.items()]
    rows += [[name, f"-${val:,.2f}"] for name, val in liabilities.items()]
    rows.append(["Net Worth", f"${result['net_worth']:,.2f}"])
    path = tables.transparent_table(["Category", "Value"], rows, title="Net Worth", filename="networth_table.png")
    print(f"  Table saved to: {path}")


def run_asset_allocation_questionnaire():
    print("\n-- Asset Allocation Questionnaire --")
    print("  NOTE: this maps your answers to a GENERIC textbook model portfolio.")
    print("  It is educational, not personalized financial advice.\n")
    total_score = 0
    for q in asset_allocation_questionnaire.QUESTIONS:
        total_score += prompt_choice(q["prompt"], q["options"])
    result = asset_allocation_questionnaire.score_to_portfolio(total_score)
    print(f"\n  Risk profile: {result['risk_profile']} (score {result['score']}/9)")
    print(f"  Generic model allocation: {result['allocation']}")
    rows = [[asset, f"{pct:.0%}"] for asset, pct in result["allocation"].items()]
    rows.insert(0, ["Risk Profile", result["risk_profile"]])
    path = tables.transparent_table(["Category", "Value"], rows, title="Asset Allocation",
                                     filename="assetalloc_table.png")
    print(f"  Table saved to: {path}")


def run_dcf():
    print("\n-- DCF Company Valuation --")
    n = prompt_int("Number of forecast years")
    fcfs = [prompt_float(f"  Year {i+1} free cash flow ($M)") for i in range(n)]
    discount_rate = prompt_float("Discount rate / WACC (ex. 0.09)")
    terminal_growth = prompt_float("Terminal growth rate (ex. 0.025)")
    shares = prompt_float("Shares outstanding (millions)")
    net_debt = prompt_float("Net debt ($M)")
    result = dcf.dcf_valuation(fcfs, discount_rate, terminal_growth, shares, net_debt)
    print(f"  Enterprise Value = ${result['enterprise_value']:,.2f}M")
    print(f"  Equity Value = ${result['equity_value']:,.2f}M")
    print(f"  Implied Share Price = ${result['implied_share_price']:,.2f}")
    path = tables.transparent_table(
        ["Metric", "Value"], [["Enterprise Value", f"${result['enterprise_value']:,.2f}M"],
                               ["Equity Value", f"${result['equity_value']:,.2f}M"],
                               ["Implied Share Price", f"${result['implied_share_price']:,.2f}"]],
        title="DCF Valuation", filename="dcf_table.png")
    print(f"  Table saved to: {path}")


def run_ratios():
    print("\n-- Fundamental Ratio Analysis --")
    price = prompt_float("Price per share")
    eps = prompt_float("EPS (earnings per share)")
    bvps = prompt_float("Book value per share")
    rev_ps = prompt_float("Revenue per share")
    result = ratios.valuation_ratios(price, eps, bvps, rev_ps)
    for k, v in result.items():
        print(f"  {k} = {v:.2f}" if v is not None else f"  {k} = N/A")
    rows = [[k, f"{v:.2f}" if v is not None else "N/A"] for k, v in result.items()]
    path = tables.transparent_table(["Ratio", "Value"], rows, title="Fundamental Ratios", filename="ratios_table.png")
    print(f"  Table saved to: {path}")


def run_real_estate():
    print("\n-- Rental Property Investment Analysis --")
    price = prompt_float("Purchase price")
    down_pct = prompt_float("Down payment % (ex. 0.20)")
    closing = prompt_float("Closing costs")
    rate = prompt_float("Mortgage rate (ex. 0.065)")
    years = prompt_float("Loan term (years)")
    gross_rent = prompt_float("Gross annual rental income")
    vacancy = prompt_float("Vacancy rate (ex. 0.05)")
    opex = prompt_float("Annual operating expenses (taxes, insurance, maintenance)")
    result = real_estate.rental_property_summary(price, down_pct, closing, rate, years, gross_rent, vacancy, opex)
    print(f"  NOI = ${result['noi']:,.2f}")
    print(f"  Cap Rate = {result['cap_rate']:.4f}")
    print(f"  Annual Cash Flow = ${result['annual_cash_flow']:,.2f}")
    print(f"  Cash-on-Cash Return = {result['cash_on_cash_return']:.4f}")
    path = tables.transparent_table(
        ["Metric", "Value"], [["NOI", f"${result['noi']:,.2f}"], ["Cap Rate", f"{result['cap_rate']:.4f}"],
                               ["Annual Cash Flow", f"${result['annual_cash_flow']:,.2f}"],
                               ["Cash-on-Cash Return", f"{result['cash_on_cash_return']:.4f}"]],
        title="Rental Property Analysis", filename="realestate_table.png")
    print(f"  Table saved to: {path}")


def run_budgeting():
    print(disclaimer.DISCLAIMER)
    print("\n-- 50/30/20 Budget --")
    income = prompt_float("Monthly take-home pay")
    result = budgeting.fifty_thirty_twenty(income)
    print(f"  Needs (50%): ${result['needs']:,.2f}")
    print(f"  Wants (30%): ${result['wants']:,.2f}")
    print(f"  Savings & debt payoff (20%): ${result['savings_and_debt_payoff']:,.2f}")
    path = tables.transparent_table(
        ["Category", "Amount"], [["Needs (50%)", f"${result['needs']:,.2f}"],
                                  ["Wants (30%)", f"${result['wants']:,.2f}"],
                                  ["Savings & Debt Payoff (20%)", f"${result['savings_and_debt_payoff']:,.2f}"]],
        title="50/30/20 Budget", filename="budget_table.png")
    print(f"  Table saved to: {path}")


def run_emergency_fund():
    print(disclaimer.DISCLAIMER)
    print("\n-- Emergency Fund Calculator --")
    monthly_expenses = prompt_float("Monthly essential expenses")
    months = prompt_float("Target months of coverage (typically 3-6)")
    current = prompt_float("Current emergency savings")
    contribution = prompt_float("Monthly contribution toward this goal")
    target = emergency_fund.emergency_fund_target(monthly_expenses, months)
    covered = emergency_fund.months_covered_by_current_savings(current, monthly_expenses)
    to_go = emergency_fund.months_to_reach_target(current, target, contribution)
    print(f"  Target fund size: ${target:,.2f}")
    print(f"  Currently covers: {covered:.1f} months of expenses")
    print(f"  Months to reach target at this contribution rate: {to_go:.1f}")
    path = tables.transparent_table(
        ["Metric", "Value"], [["Target Fund Size", f"${target:,.2f}"],
                               ["Currently Covers", f"{covered:.1f} months"],
                               ["Months to Reach Target", f"{to_go:.1f}"]],
        title="Emergency Fund", filename="emergencyfund_table.png")
    print(f"  Table saved to: {path}")


def run_savings_goal():
    print(disclaimer.DISCLAIMER)
    print("\n-- Savings Goal Calculator --")
    goal = prompt_float("Goal amount")
    months = prompt_float("Months until you need it")
    ret = prompt_float("Expected annual return on savings (0 if just a savings account)")
    current = prompt_float("Current savings toward this goal")
    monthly = savings_goal.monthly_savings_needed(goal, months, ret, current)
    print(f"  Monthly savings needed: ${monthly:,.2f}")
    rows = [["Goal Amount", f"${goal:,.2f}"], ["Monthly Savings Needed", f"${monthly:,.2f}"]]
    if ret > 0:
        doubling_years = savings_goal.rule_of_72(ret)
        print(f"  (Rule of 72: at {ret:.1%}, money roughly doubles every {doubling_years:.1f} years)")
        rows.append(["Rule of 72 (Doubling Time)", f"{doubling_years:.1f} years"])
    path = tables.transparent_table(["Metric", "Value"], rows, title="Savings Goal", filename="savingsgoal_table.png")
    print(f"  Table saved to: {path}")


def run_traditional_vs_roth():
    print(disclaimer.DISCLAIMER)
    print(disclaimer.TAX_TREATMENT_NOTE)
    print("\n-- Traditional vs. Roth Comparison --")
    contribution = prompt_float("Annual contribution amount")
    years = prompt_float("Years until retirement")
    ret = prompt_float("Expected annual return (ex. 0.07)")
    current_tax = prompt_float("Your current tax rate (ex. 0.24)")
    retirement_tax = prompt_float("Assumed tax rate in retirement (ex. 0.22)")
    result = traditional_vs_roth.compare_traditional_vs_roth(contribution, years, ret, current_tax, retirement_tax)
    print(f"  Traditional after-tax value: ${result['traditional_after_tax_value']:,.2f}")
    print(f"  Roth after-tax value:        ${result['roth_after_tax_value']:,.2f}")
    print(f"  Difference (Roth - Traditional): ${result['difference']:,.2f}")
    path = tables.head_to_head_table(
        "Traditional", "Roth", {"After-Tax Value": (result["traditional_after_tax_value"], result["roth_after_tax_value"])},
        title="Traditional vs. Roth", filename="traditional_vs_roth_table.png")
    print(f"  Table saved to: {path}")
    print(f"  {result['note']}")


def run_sequence_of_returns():
    print(disclaimer.DISCLAIMER)
    print(disclaimer.SEQUENCE_OF_RETURNS_NOTE)
    print("\n-- Sequence-of-Returns Risk Demo --")
    print("  (Uses an illustrative example return sequence -- not a real market forecast)")
    starting_balance = prompt_float("Starting retirement balance")
    withdrawal = prompt_float("Fixed annual withdrawal")
    returns = [-0.20, -0.10, 0.08, 0.12, 0.10, 0.09, 0.07, 0.11, 0.06, 0.08]
    result = sequence_of_returns.compare_forward_vs_reverse_sequence(starting_balance, returns, withdrawal)
    avg_return = sum(returns) / len(returns)
    print(f"  Average annual return (identical both ways): {avg_return:.4f}")
    print(f"  Forward order ending balance:  ${result['forward_order']['ending_balance']:,.2f}")
    print(f"  Reversed order ending balance: ${result['reversed_order']['ending_balance']:,.2f}")
    path = charts.plot_sequence_of_returns(result["forward_order"]["balances"], result["reversed_order"]["balances"])
    print(f"  Chart saved to: {path}")


def run_insurance_needs():
    print(disclaimer.DISCLAIMER)
    print("\n-- Life Insurance Needs (DIME Method) --")
    debt = prompt_float("Non-mortgage debt (credit cards, car loans, etc.)")
    income = prompt_float("Annual income")
    years = prompt_float("Years of income replacement needed")
    mortgage = prompt_float("Remaining mortgage balance")
    education = prompt_float("Estimated future education costs")
    result = insurance_needs.dime_method(debt, income, years, mortgage, education)
    print(f"  Total estimated coverage need: ${result['total_coverage_need']:,.2f}")
    path = tables.transparent_table(
        ["Component", "Amount"], [["Debt", f"${result['debt']:,.2f}"],
                                   ["Income Replacement", f"${result['income_replacement']:,.2f}"],
                                   ["Mortgage", f"${result['mortgage']:,.2f}"],
                                   ["Education", f"${result['education']:,.2f}"],
                                   ["Total Coverage Need", f"${result['total_coverage_need']:,.2f}"]],
        title="Life Insurance Needs (DIME)", filename="insurance_table.png")
    print(f"  Table saved to: {path}")


def run_debt_to_income():
    print(disclaimer.DISCLAIMER)
    print("\n-- Debt-to-Income Ratio --")
    monthly_debt = prompt_float("Total monthly debt payments")
    gross_income = prompt_float("Gross monthly income")
    result = debt_to_income.dti_ratio(monthly_debt, gross_income)
    print(f"  DTI Ratio: {result['dti_ratio']:.4f}")
    print(f"  Assessment: {result['assessment']}")
    path = tables.color_coded_metric_table(
        {"DTI Ratio": result["dti_ratio"]}, {"DTI Ratio": (0.36, 0.43, False)},
        title="Debt-to-Income Ratio", filename="dti_table.png")
    print(f"  Table saved to: {path}")


ACTIONS = {
    "1": run_tvm, "2": run_bonds, "3": run_capital_budgeting,
    "4": run_options, "5": run_taxes, "6": run_risk_stats,
    "7": run_portfolio_opt, "8": run_option_pricing, "9": run_risk_analysis,
    "10": run_performance_metrics,
    "11": run_retirement, "12": run_loan_amortization, "13": run_debt_payoff,
    "14": run_net_worth, "15": run_asset_allocation_questionnaire,
    "16": run_dcf, "17": run_ratios,
    "18": run_real_estate,
    "19": run_budgeting, "20": run_emergency_fund, "21": run_savings_goal,
    "22": run_traditional_vs_roth, "23": run_sequence_of_returns,
    "24": run_insurance_needs, "25": run_debt_to_income,
    "26": studio.run_studio,
}


def main():
    while True:
        print(MENU)
        choice = input("Select an option: ").strip()
        if choice == "0":
            print("Goodbye.")
            break
        action = ACTIONS.get(choice)
        if action:
            try:
                action()
            except Exception as e:
                print(f"  Error: {e}")
        else:
            print("  Invalid option, try again.")


if __name__ == "__main__":
    main()
