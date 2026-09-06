"""
Data for the Guide and Glossary pages: navigation targets (which sidebar
category + tool each term maps to) plus the actual glossary/guide content,
relabeled "Category / Term" style instead of the original numbered list.
"""

# Maps a short id -> (sidebar category, tool selectbox label or None if the
# category has only one tool / no selectbox at all)
NAV_MAP = {
    "tvm": ("Classical Finance", "Time Value of Money"),
    "bonds": ("Classical Finance", "Bond Pricing / YTM"),
    "capbud": ("Classical Finance", "Capital Budgeting (NPV/IRR)"),
    "options": ("Classical Finance", "Options Payoff"),
    "taxes": ("Classical Finance", "Progressive Tax Calculator"),
    "riskstats": ("Classical Finance", "Risk & Portfolio Statistics"),
    "portopt": ("Quant Finance", "Portfolio Optimization (Markowitz)"),
    "optprice": ("Quant Finance", "Option Pricing (Black-Scholes vs Monte Carlo)"),
    "riskanalysis": ("Quant Finance", "Risk Analysis (VaR/CVaR)"),
    "perfmetrics": ("Quant Finance", "Risk-Adjusted Performance"),
    "retirement": ("Personal Finance & Planning", "Retirement Projection"),
    "loan": ("Personal Finance & Planning", "Loan / Mortgage Amortization"),
    "debtpayoff": ("Personal Finance & Planning", "Debt Payoff Strategy"),
    "networth": ("Personal Finance & Planning", "Net Worth Calculator"),
    "assetalloc": ("Personal Finance & Planning", "Asset Allocation Questionnaire"),
    "dcf": ("Corporate Finance & Valuation", "DCF Company Valuation"),
    "ratios": ("Corporate Finance & Valuation", "Fundamental Ratio Analysis"),
    "realestate": ("Real Estate", None),
    "budgeting": ("Personal Finance Guide", "Budgeting (50/30/20)"),
    "emergency": ("Personal Finance Guide", "Emergency Fund"),
    "savingsgoal": ("Personal Finance Guide", "Savings Goal (+ Rule of 72)"),
    "tradroth": ("Personal Finance Guide", "Traditional vs. Roth"),
    "seqreturns": ("Personal Finance Guide", "Sequence-of-Returns Risk Demo"),
    "insurance": ("Personal Finance Guide", "Life Insurance Needs (DIME)"),
    "dti": ("Personal Finance Guide", "Debt-to-Income Ratio"),
    "stocktrend": ("Stock Market", "Stock Trend Analysis"),
    "stockcompare": ("Stock Market", "Stock Comparison (Multi-Ticker)"),
    "aiguide": ("AI Financial Guide", None),
}

# Each entry: (display_label, nav_id, description)
GLOSSARY_SECTIONS = [
    ("Classical Finance", [
        ("Classical Finance / Time Value of Money", "tvm",
         "What is money worth over time? FV = PV(1+r)^n. The single most foundational formula in "
         "finance -- almost everything else builds on it."),
        ("Classical Finance / Bond Pricing & YTM", "bonds",
         "Prices a coupon-paying bond and solves for Yield to Maturity -- the real annualized return "
         "you'd earn holding it to maturity, not just the coupon rate."),
        ("Classical Finance / Capital Budgeting (NPV/IRR)", "capbud",
         "How a company (or you) decides if a project is worth doing. NPV converts future cash flows "
         "to today's dollars; IRR is the rate where NPV = 0."),
        ("Classical Finance / Options Payoff", "options",
         "Profit/loss diagrams for buying or writing calls and puts -- the classic hockey-stick payoff "
         "curve."),
        ("Classical Finance / Progressive Tax Calculator", "taxes",
         "Calculates real total tax owed and effective rate under a progressive bracket system -- only "
         "the income within a bracket is taxed at that bracket's rate."),
        ("Classical Finance / Risk & Portfolio Statistics", "riskstats",
         "Expected return, variance, and standard deviation from a set of economic scenarios -- the "
         "mathematical definition of risk in finance."),
    ]),
    ("Quant Finance", [
        ("Quant Finance / Portfolio Optimization (Markowitz)", "portopt",
         "Modern Portfolio Theory: finds the mix of assets with the best possible return for a given "
         "level of risk, and plots the efficient frontier."),
        ("Quant Finance / Option Pricing (Black-Scholes vs. Monte Carlo)", "optprice",
         "Two different methods for pricing an option before expiration -- a closed-form formula vs. "
         "thousands of simulated price paths -- that should agree with each other."),
        ("Quant Finance / Risk Analysis (VaR/CVaR)", "riskanalysis",
         "VaR: the worst loss you're likely to see X% of the time. CVaR: the average loss specifically "
         "on the worst days -- the more complete risk number."),
        ("Quant Finance / Risk-Adjusted Performance", "perfmetrics",
         "Sharpe and Sortino ratios -- how much return you're getting per unit of risk taken, not just "
         "raw returns."),
    ]),
    ("Personal Finance & Planning", [
        ("Personal Finance & Planning / Retirement Projection", "retirement",
         "Projects 401k/Roth IRA balance growth from your contributions, employer match, and expected "
         "return -- visualizing the power of compound growth."),
        ("Personal Finance & Planning / Loan / Mortgage Amortization", "loan",
         "The full month-by-month breakdown of a loan payment, and the often-shocking total interest "
         "paid over its life."),
        ("Personal Finance & Planning / Debt Payoff Strategy", "debtpayoff",
         "Avalanche (highest interest first, mathematically optimal) vs. Snowball (smallest balance "
         "first, better for motivation) -- compared with real dollar amounts."),
        ("Personal Finance & Planning / Net Worth Calculator", "networth",
         "Assets minus liabilities -- the single number most commonly used to track financial progress "
         "over time."),
        ("Personal Finance & Planning / Asset Allocation Questionnaire", "assetalloc",
         "Maps your risk tolerance to a generic textbook model portfolio. Educational, not personalized "
         "advice."),
    ]),
    ("Corporate Finance & Valuation", [
        ("Corporate Finance & Valuation / DCF Company Valuation", "dcf",
         "Discounted Cash Flow: projects a company's future cash flows and discounts them to today's "
         "dollars using WACC, producing an implied share price."),
        ("Corporate Finance & Valuation / Fundamental Ratio Analysis", "ratios",
         "P/E, P/B, P/S, and ROE -- the standard at-a-glance numbers for judging whether a stock is "
         "cheap or expensive."),
    ]),
    ("Real Estate", [
        ("Real Estate / Rental Property Investment Analysis", "realestate",
         "Cap Rate (return ignoring the mortgage) and Cash-on-Cash Return (your actual return on cash "
         "invested) -- the two numbers real estate investors quote."),
    ]),
    ("Personal Finance Guide", [
        ("Personal Finance Guide / Budgeting (50/30/20)", "budgeting",
         "A simple, widely-taught framework: 50% needs, 30% wants, 20% savings and debt payoff."),
        ("Personal Finance Guide / Emergency Fund", "emergency",
         "Standard guidance: keep 3-6 months of essential expenses liquid before investing "
         "aggressively."),
        ("Personal Finance Guide / Savings Goal (+ Rule of 72)", "savingsgoal",
         "How much to save monthly to hit a specific goal by a specific date, plus the Rule of 72 for "
         "quick doubling-time estimates."),
        ("Personal Finance Guide / Traditional vs. Roth IRA", "tradroth",
         "Traditional: pre-tax now, taxed on withdrawal. Roth: post-tax now, tax-free withdrawal. "
         "Mathematically identical if your tax rate never changes."),
        ("Personal Finance Guide / Sequence-of-Returns Risk Demo", "seqreturns",
         "Proves with real math that the ORDER of returns matters in retirement, not just the average "
         "-- a market crash in your first withdrawal years can permanently hurt you."),
        ("Personal Finance Guide / Life Insurance Needs (DIME)", "insurance",
         "Debt + Income replacement + Mortgage + Education -- a standard rule-of-thumb framework for "
         "estimating coverage needs."),
        ("Personal Finance Guide / Debt-to-Income Ratio", "dti",
         "What percentage of your gross income already goes to debt payments -- the number lenders "
         "check before approving new debt."),
    ]),
    ("Stock Market", [
        ("Stock Market / Stock Trend Analysis", "stocktrend",
         "Real price data with moving averages, Bollinger Bands, and RSI for a single ticker."),
        ("Stock Market / Stock Comparison (Multi-Ticker)", "stockcompare",
         "Risk vs. return, correlation, and return-spread comparison across several stocks at once."),
    ]),
]

# Each step: (description text, nav_id or None)
GUIDE_SCENARIOS = [
    ("Planning for Retirement", [
        ("Financial Health Scorecard -- baseline check before committing money long-term", None),
        ("Net Worth -- know your starting point", "networth"),
        ("Emergency Fund -- lock in your safety net first", "emergency"),
        ("Traditional vs. Roth -- decide the tax treatment of new contributions", "tradroth"),
        ("Retirement Projection -- model the actual growth", "retirement"),
        ("Asset Allocation Questionnaire -- find your risk tolerance", "assetalloc"),
        ("Portfolio Optimization -- build the investment mix", "portopt"),
        ("Sequence-of-Returns Risk -- understand the risk that shows up once you start withdrawing", "seqreturns"),
        ("Risk Analysis and Risk-Adjusted Performance -- ongoing checks as the account grows", "riskanalysis"),
    ]),
    ("Buying a Home", [
        ("Net Worth -- do you have the down payment without gutting everything else", "networth"),
        ("Debt-to-Income Ratio -- the number your lender will calculate anyway", "dti"),
        ("Emergency Fund -- make sure the down payment doesn't wipe out your cushion", "emergency"),
        ("Time Value of Money -- sanity-check rent-vs-buy", "tvm"),
        ("Loan / Mortgage Amortization -- compare actual loan offers", "loan"),
    ]),
    ("Getting Out of Debt", [
        ("Net Worth -- see the whole picture, not just one balance", "networth"),
        ("Debt-to-Income Ratio -- understand how strained your income already is", "dti"),
        ("Budgeting (50/30/20) -- find the cash you can redirect", "budgeting"),
        ("Debt Payoff Strategy -- build the real plan, Avalanche vs. Snowball", "debtpayoff"),
        ("Emergency Fund -- decide how much stays liquid while you attack debt", "emergency"),
    ]),
    ("Starting to Invest for the First Time", [
        ("Asset Allocation Questionnaire -- risk tolerance before picking anything", "assetalloc"),
        ("Risk & Portfolio Statistics -- understand what 'risk' means mathematically", "riskstats"),
        ("Portfolio Optimization -- build a diversified starting mix", "portopt"),
        ("Stock Trend Analysis / Stock Comparison -- research specific holdings", "stocktrend"),
        ("Risk-Adjusted Performance -- judge your results properly once you have a track record", "perfmetrics"),
    ]),
    ("Protecting Your Family (Insurance)", [
        ("Net Worth -- baseline of what you already have", "networth"),
        ("Life Insurance Needs (DIME) -- estimate the actual coverage gap", "insurance"),
        ("Emergency Fund -- insurance and liquid savings do different jobs; you want both", "emergency"),
    ]),
    ("Becoming a Landlord / Buying a Rental Property", [
        ("Net Worth and Debt-to-Income Ratio -- can you actually afford this on top of what you owe", "networth"),
        ("Loan / Mortgage Amortization -- model the financing", "loan"),
        ("Rental Property Investment Analysis -- cap rate and cash-on-cash return", "realestate"),
        ("Capital Budgeting (NPV/IRR) -- treat the purchase like a project decision", "capbud"),
    ]),
    ("Picking Individual Stocks", [
        ("Fundamental Ratio Analysis -- the fast screen: cheap or expensive", "ratios"),
        ("DCF Valuation -- what the company's actually worth, independent of price", "dcf"),
        ("Bond Pricing / YTM -- a comparison point against what a bond would pay instead", "bonds"),
        ("Stock Trend Analysis and Stock Comparison -- the research layer", "stocktrend"),
        ("Risk-Adjusted Performance -- judge how it's actually done, not just whether it's up", "perfmetrics"),
    ]),
    ("Trading or Hedging with Options", [
        ("Options Payoff Calculator -- understand the basic shape before risking money", "options"),
        ("Option Pricing (Black-Scholes vs. Monte Carlo) -- is what you'd pay actually fair", "optprice"),
        ("Risk Analysis (VaR/CVaR) -- options can lose fast; know your real worst case", "riskanalysis"),
        ("Risk-Adjusted Performance -- judge the strategy honestly over time", "perfmetrics"),
    ]),
    ("Buying Bonds for Your Own Portfolio", [
        ("Bond Pricing / YTM -- price it and know your real return", "bonds"),
        ("Risk & Portfolio Statistics -- see how it moves relative to the rest of your holdings", "riskstats"),
        ("Risk Analysis (VaR/CVaR) -- bonds aren't risk-free; rate moves still hurt", "riskanalysis"),
    ]),
    ("A Big Personal Investment Decision", [
        ("Time Value of Money -- the foundational 'is this worth it' math", "tvm"),
        ("Capital Budgeting (NPV/IRR) -- the actual go/no-go decision", "capbud"),
        ("Risk & Portfolio Statistics -- model best-case/worst-case outcomes, not just one guess", "riskstats"),
    ]),
    ("Saving for a Big Goal", [
        ("Net Worth -- know what you're working with", "networth"),
        ("Budgeting (50/30/20) -- find the room in your monthly cash flow", "budgeting"),
        ("Savings Goal Calculator + Rule of 72 -- exactly how much to set aside", "savingsgoal"),
        ("Emergency Fund -- make sure this goal doesn't cannibalize your safety net", "emergency"),
    ]),
    ("Filing Taxes / Managing Your Tax Bill", [
        ("Progressive Tax Calculator -- know your actual total tax and effective rate", "taxes"),
        ("Traditional vs. Roth -- your contribution choices this year directly change your tax bill", "tradroth"),
    ]),
    ("Annual Financial Check-Up", [
        ("Financial Health Scorecard -- the fast diagnostic", None),
        ("Net Worth -- track the trend year over year", "networth"),
        ("Debt-to-Income Ratio and Emergency Fund -- the two numbers worth rechecking annually", "dti"),
        ("Budgeting (50/30/20) -- recheck as income or expenses shift", "budgeting"),
        ("Savings Goal Calculator -- are you still on pace", "savingsgoal"),
        ("Traditional vs. Roth and Asset Allocation Questionnaire -- revisit if your situation genuinely changed", "tradroth"),
    ]),
]
