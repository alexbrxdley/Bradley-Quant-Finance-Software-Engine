"""
Standard disclaimer shown at the start of the Personal Finance Guide section.
"""

DISCLAIMER = """
This tool is built by a data/quant enthusiast, not a licensed
financial advisor, CFP, CPA, or tax professional. Everything here
is standard textbook math (the same formulas any personal finance
course teaches), not personalized advice. Tax rules, contribution
limits, and account rules change and vary by state/situation --
verify anything that matters against current IRS guidance or a
licensed professional before acting on it.
"""

TAX_TREATMENT_NOTE = """
  401k/Traditional IRA vs. Roth -- the core tax difference:
    Traditional (401k/Traditional IRA): contributions are PRE-TAX
      (they reduce your taxable income now), but withdrawals in
      retirement are taxed as ordinary income.
    Roth (Roth 401k/Roth IRA): contributions are POST-TAX (no
      deduction now), but qualified withdrawals in retirement are
      completely tax-free -- including all the growth.
    Which is better depends heavily on whether you expect your tax
    rate to be higher now or in retirement -- a genuinely uncertain,
    personal question this tool does not try to answer for you.
"""

SEQUENCE_OF_RETURNS_NOTE = """
  Sequence-of-returns risk -- why WHEN you get bad returns matters,
  not just the average return:
    Once you start withdrawing money in retirement, a market crash
    in your FIRST few retirement years can permanently damage your
    portfolio's longevity -- even if the exact same returns, in a
    different order, would have been fine. This is because you're
    selling shares at depressed prices to fund withdrawals, leaving
    fewer shares to participate in the eventual recovery. The demo
    below shows this with real math: identical returns, reversed
    order, different ending balance.
"""
