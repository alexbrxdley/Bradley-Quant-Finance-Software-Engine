<h1 align="center">
Bradley Quant
</h1>

<p align="center">
<img src="assets/banner.png" width="100%">
</p>

<p align="center">
<em>Bradley Quant Finance Software Engine</em>
</p>

![Python](https://img.shields.io/badge/Python-3.12-blue)
![Streamlit](https://img.shields.io/badge/Dashboard-Streamlit-red)
![Data](https://img.shields.io/badge/Data-yfinance-orange)
![License](https://img.shields.io/badge/License-MIT-green)

<p align="center">
<a href="https://alexbrxdley.github.io/Bradley-Quant-Finance-Software-Engine/"><strong>Live marketing site</strong></a>
&nbsp;&middot;&nbsp;
<a href="https://bradleyquant.streamlit.app"><strong>Live interactive dashboard</strong></a>
</p>

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [How It Works](#how-it-works)
- [Technologies Used](#technologies-used)
- [Project Structure](#project-structure)
- [Installation](#installation)
- [Usage](#usage)
- [The Streamlit Dashboard](#the-streamlit-dashboard)
- [The AI Financial Guide](#the-ai-financial-guide)
- [Customization](#customization)
- [Future Improvements](#future-improvements)
- [Troubleshooting](#troubleshooting)
- [Author](#author)
- [License](#license)

---

# Overview

Bradley Quant is a financial analysis engine that spans classical finance,
quantitative finance, personal financial planning, corporate valuation, real
estate investment analysis, and live stock market research, all built on one
shared calculation engine and one shared visualization system.

Every formula is real, tested, and grounded in standard, well-established
finance theory: time value of money, Markowitz portfolio optimization,
Black-Scholes and Monte Carlo option pricing, discounted cash flow valuation,
Value at Risk, and more. Nothing here is a black box, every calculator's
underlying formula is documented in `glossary.txt`.

The project is built around a genuine classical-vs-quantum comparison: the
same portfolio optimization and option pricing problems are solved using both
traditional closed-form/simulation methods and quantum-computing approaches
(QAOA and quantum amplitude estimation, scaffolded and ready to build out via
IBM Quantum), so the quantitative differences between the two approaches are
visible side by side rather than asserted.

This project is part of my finance and quantitative analytics portfolio,
built to demonstrate the same end-to-end pipeline used in real quant
development, financial engineering, and fintech roles: from raw data and
formulas, through a tested calculation layer, to polished, interactive,
publication-ready output.

## Why This Matters

Quant desks, fintech products, and personal finance platforms all rely on
the same underlying pattern this project demonstrates: turning financial
formulas into reliable, tested software, then wrapping that software in an
interface a non-technical user can actually use. This project builds that
full pipeline from scratch, including the parts most portfolio projects
skip: a real visualization engine with consistent styling and color-coding,
a dashboard composer, and an AI assistant layer wired to the underlying
calculators via tool use.

---

# Features

## Classical Finance

Time value of money, bond pricing and YTM, capital budgeting (NPV/IRR),
options payoff diagrams, progressive tax calculation, and risk/portfolio
statistics -- the formulas every finance role assumes you already know.

## Quant Finance

Classical Markowitz portfolio optimization (with a quantum QAOA counterpart
scaffolded for side-by-side comparison), Black-Scholes vs. Monte Carlo
option pricing (with quantum amplitude estimation scaffolded), VaR/CVaR risk
analysis, and Sharpe/Sortino/Treynor risk-adjusted performance.

## Personal Finance & Planning

Retirement projection (401k/Roth IRA growth modeling), loan/mortgage
amortization, debt payoff strategy comparison (Avalanche vs. Snowball),
net worth tracking, and a risk-tolerance-based asset allocation
questionnaire.

## Corporate Finance & Valuation

Discounted Cash Flow (DCF) company valuation with WACC calculation, and
fundamental ratio analysis (P/E, P/B, P/S, ROE).

## Real Estate

Rental property investment analysis: cap rate and cash-on-cash return, the
two numbers real estate investors actually quote.

**Bradley Rent Rating** -- a custom-built short-term-rental viability score
(0-100), not a standard textbook formula. Combines a value score (price per
square foot against user-provided comps), a location score (walkability,
safety, demand proximity), and a revenue score (annualized STR yield against
purchase price), then applies a regulatory risk penalty as a *multiplier*
rather than simply subtracting it -- a straight subtraction let a property in
a city with near-prohibitive short-term-rental restrictions still score as
"Excellent," which is precisely backwards; the multiplier means heavy
regulatory risk meaningfully caps the score no matter how good the
underlying numbers look.

## Personal Finance Guide

Budgeting (50/30/20), emergency fund planning, savings goal calculation
(with the Rule of 72), Traditional vs. Roth tax-treatment comparison (with
a real worked proof of when they're mathematically identical),
sequence-of-returns risk demonstration, life insurance needs (DIME method),
and debt-to-income ratio -- every tool opens with a plain disclaimer: this
is textbook math, not licensed financial advice.

## Stock Market

Real price data via yfinance (with a clean fallback to labeled simulated
data when offline), moving averages, Bollinger Bands, RSI, single-stock
trend analysis, and multi-stock comparison (risk/return scatter,
correlation network, small multiples, return-spread box plots).

**Bradley Timing Rating** -- a custom-built entry-timing score (0-100) for a
single stock, blending five weighted components: valuation (price
percentile against the stock's own history), momentum (RSI and distance
from the 52-week high), mean reversion (z-score against a rolling average),
volatility (current realized volatility against its own longer-run
average), and macro context (the S&P 500's own momentum, since a stock
doesn't trade in a vacuum). The simulated-data fallback classifies tickers
by asset type (crypto, broad index fund, individual stock) so a fallback
run on BTC and a fallback run on SPY don't get identical volatility
characteristics just because they share the same offline code path.

The Stock Market dashboard page itself also carries: a continuously
scrolling live price ticker (percent change, Playfair Display, fetched
server-side via yfinance -- comparing the last two available trading days'
closes, which on a weekend naturally becomes Friday's actual change without
any explicit day-of-week logic), a market headlines crawl, and a volume
equalizer, all above the calculator tools themselves.

## Visualization Engine

~20 distinct chart types (bar, scatter, line/trend, waterfall, radar,
Sankey money-flow diagrams, histogram, box/violin plots, density plots,
network diagrams, calendar heat maps, bump charts, momentum charts, and
more), every one rendered white-on-transparent for the dark theme used
throughout this site, every one available in a standard color mode or a
diagnostic red-green color-coded mode. Metrics that don't naturally produce
a chart get a clean, transparent, white-bordered table image instead --
never a bare printed number with nothing to show for it.

## Visualization Studio

An interactive picker that generates every applicable visualization for a
chosen metric at once, then lets you save individually, combine them into
one dashboard, switch the whole set to red-green color-coding without
re-entering any numbers, or build a custom dashboard by hand-picking one
visualization from each of several different metrics in sequence.

## AI Financial Guide

A chat interface (in the Streamlit dashboard) wired to the Groq API (free)
via tool use: describe a financial situation in plain language, and the
assistant identifies which calculator(s) apply, asks for the specific
numbers it needs, runs the real underlying Python functions, and returns
both the answer and an auto-generated chart.

---

# How It Works

## Architecture Diagram

```
                    User Input
                        |
                        v
        +-------------------------------+
        |   Bradley Quant Engine        |
        |   Python Calculation Layer    |
        +-------------------------------+
                        |
        +---------------+----------------+
        |                                |
        v                                v
  Classical / Quant /              Live Market Data
  Personal / Corporate /           (yfinance, with
  Real Estate Formulas             offline fallback)
        |                                |
        +---------------+----------------+
                        |
                        v
        +-------------------------------+
        |  Visualization Engine         |
        |  ~20 chart types, white/      |
        |  transparent, default or      |
        |  red-green color-coded        |
        +-------------------------------+
                        |
        +---------------+----------------+
        |                                |
        v                                v
  Terminal CLI (bradley.bat)      Streamlit Dashboard
  + Visualization Studio          + AI Financial Guide
        |                                |
        +---------------+----------------+
                        |
                        v
              Generated Visualizations
              (visualizations/ folder)
```

## Workflow

```
1. User picks a category and a tool
   (terminal menu, Streamlit sidebar, or plain-language AI chat)
                |
                v
2. Inputs are collected
   (interactive prompts, form fields, or parsed from conversation)
                |
                v
3. The real calculation runs
   (same Python functions regardless of interface)
                |
                v
4. Every applicable visualization is generated
   (chart if the data supports one, otherwise a clean table image)
                |
                v
5. Output is saved to visualizations/ and displayed
   (terminal path, inline Streamlit image, or chat response)
```

---

# Technologies Used

## Programming Language

- Python

## Core Calculation

- NumPy, SciPy, pandas, numpy-financial

## Data

- yfinance (free, near-real-time stock price data)

## Visualization

- Matplotlib, Pillow (PIL)

## Interactive Dashboard

- Streamlit

## AI Assistant

- Groq API (free, via tool use)

## Development Tools

- Visual Studio Code
- Git/GitHub

## Finance & Quant Skills Applied

- Time value of money and fixed income valuation
- Modern Portfolio Theory (Markowitz optimization)
- Derivatives pricing (Black-Scholes, Monte Carlo simulation)
- Risk management (VaR, CVaR, risk-adjusted performance)
- Corporate valuation (DCF, fundamental analysis)
- Personal financial planning
- Real estate investment analysis
- Data visualization and dashboard design

---

# Project Structure

```
Bradley Quant/

│
├── python/
│   ├── main.py                    (terminal CLI entry point)
│   ├── classical/                 (TVM, bonds, capital budgeting, options, taxes, risk stats)
│   ├── quant/                     (portfolio optimization, option pricing, risk analysis, performance)
│   ├── personal/                  (retirement, loans, debt payoff, budgeting, and more)
│   ├── valuation/                 (DCF, fundamental ratios)
│   ├── real_estate/               (rental property analysis)
│   ├── stock_market/              (live quotes, trend analysis)
│   ├── data/                      (market data caching)
│   └── visuals/                   (chart engine, tables, dashboard composer, Visualization Studio)
│
├── streamlit/
│   ├── app.py                     (the interactive dashboard)
│   └── requirements.txt
│
├── ai_assistant/
│   ├── tools_schema.json          (calculator functions as Groq API tools)
│   ├── system_prompt.md
│   ├── server/app.py              (standalone backend, for a future non-Streamlit deployment)
│   └── requirements.txt
│
├── data/
│   └── Cached market data
│
├── visualizations/
│   └── Generated charts and tables
│
├── docs/
│   ├── index.html
│   ├── overview.md, visualizations.md, installation.md, results.md,
│   │   future-improvements.md, author.md
│   ├── site.css, _config.yml, _includes/, _layouts/
│
├── README.md
├── guide.txt                      (scenario-based: which tools to use, in what order)
├── glossary.txt                   (plain-language explanation of every tool)
├── LICENSE
├── requirements.txt
├── settings.json
└── bradley.bat
```

---

# Installation

## Clone the Repository

```bash
git clone https://github.com/alexbrxdley/Bradley-Quant-Finance-Software-Engine.git
```

Navigate into the project folder:

```bash
cd "Bradley Quant"
```

## Install Python Dependencies

```bash
pip install -r requirements.txt
```

---

# Usage

## Terminal CLI

**Windows:**

```bash
.\bradley.bat
```

**Mac/Linux:**

```bash
python3 python/main.py
```

The first run installs dependencies automatically; every run after that
launches straight into the menu.

The engine will guide you through:

1. Picking a category (Classical Finance, Quant Finance, Personal Finance &
   Planning, Corporate Finance & Valuation, Real Estate, Personal Finance
   Guide, or the Visualization Studio)
2. Entering the numbers that calculator needs
3. Getting an immediate result, plus a saved chart or table in
   `visualizations/`

---

# The Streamlit Dashboard

For the interactive, browser-based version:

```bash
pip install -r streamlit/requirements.txt
streamlit run streamlit/app.py
```

This opens the same calculation engine as a dark-themed, sidebar-navigated
dashboard: every category from the terminal CLI, plus the Stock Market
section and the AI Financial Guide chat, all with inline charts instead of
saved file paths.

## Deploying it live (free)

1. Push this repository to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io), sign in, and
   point it at this repo, with `streamlit/app.py` as the entry point
3. Streamlit Community Cloud builds and hosts it for free, at a public URL
4. That URL is what gets embedded in the GitHub Pages site (see
   `docs/index.html`)

---

# The AI Financial Guide

The AI Financial Guide tab in the Streamlit dashboard is a real, working
chat interface -- not just a mockup. Describe a financial situation in
plain language, and it identifies which calculator(s) apply, asks follow-up
questions for any numbers it needs, runs the actual underlying Python
functions (not a canned response), and returns both the answer and an
auto-generated chart.

## Activating it

It needs a free Groq API key to run (get one at [console.groq.com](https://console.groq.com/keys), no credit card required):

**Local run:** create `.streamlit/secrets.toml` in the project root:

```toml
GROQ_API_KEY = "your-key-here"
```

**Streamlit Community Cloud:** add `GROQ_API_KEY` under your deployed
app's Settings -> Secrets.

Without a key, the tab explains this clearly instead of failing silently --
every other tab and calculator works with zero configuration either way.

## How it works

`ai_assistant/tools_schema.json` describes every calculator function in the
format the Groq API's tool use expects (OpenAI-compatible). When you send a message, the
model decides which tool(s) to call and with what inputs; the app itself
executes the real Python function and feeds the result back to the model,
which turns it into a plain-language answer plus a chart. This is the same
tool-use pattern used in production AI agent systems, just scoped to this
project's own calculators.

A standalone version of this same logic also exists in
`ai_assistant/server/app.py`, structured as a Flask backend, for a future
deployment that doesn't run through Streamlit at all (e.g., a custom
JavaScript chat widget on the GitHub Pages site talking to its own hosted
server).

---

# Customization

`settings.json` is the single source of truth for tunable assumptions across
the whole project: default stock tickers, the risk-free rate, capital
budgeting discount rate defaults, Monte Carlo simulation count, VaR
confidence level, and 401k contribution limits (which change every year --
update them here, and every part of the code that checks them picks it up
automatically).

---

# Future Improvements

- Complete the quantum computing modules (`quantum_portfolio_optimize` in
  `quant/portfolio_optimization.py`, `quantum_amplitude_estimation_call` in
  `quant/option_pricing.py`) using Qiskit and real IBM Quantum hardware access
- Expand the Stock Market section with additional technical indicators and
  a true live-refresh (polling) mode
- Wire the standalone `ai_assistant/server/app.py` backend into a real
  non-Streamlit deployment
- Expand automated test coverage for the calculation layer

---

# Troubleshooting

**"No internet access" warning in the Stock Market section or the
Visualization Studio's stock tools:** yfinance needs a live connection to
Yahoo Finance. The tool falls back to clearly-labeled simulated data so the
feature still works for demonstration -- run it on a machine with internet
access for real prices.

**AI Financial Guide says no API key is configured:** see
[Activating it](#the-ai-financial-guide) above.

**A retirement contribution warning appears that seems wrong:** 401k
contribution limits change every year. Update the figures in
`settings.json` under `"retirement"` to the current IRS numbers.

---

# Author

Built by Alex Bradley as part of a quantitative finance and fintech
portfolio.

---

# License

This project is licensed under the MIT License. See `LICENSE` for details.
