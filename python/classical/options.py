"""
Options payoff / profit formulas. Direct port of Finance_Formulas_Reference.xlsx,
'Options' tab. (Simple payoff diagrams, not pricing models -- see quant/option_pricing.py
for Black-Scholes / Monte Carlo pricing.)
"""


def long_call_profit(strike: float, spot_at_expiration: float, premium_paid: float) -> float:
    """Profit from buying a call. Profit = MAX(Spot-Strike,0) - Premium"""
    payoff = max(spot_at_expiration - strike, 0)
    return payoff - premium_paid


def short_call_profit(strike: float, spot_at_expiration: float, premium_received: float) -> float:
    """Profit from writing (selling) a call. Profit = Premium - MAX(Spot-Strike,0)"""
    payoff_to_buyer = max(spot_at_expiration - strike, 0)
    return premium_received - payoff_to_buyer


def long_put_profit(strike: float, spot_at_expiration: float, premium_paid: float) -> float:
    """Profit from buying a put. Profit = MAX(Strike-Spot,0) - Premium"""
    payoff = max(strike - spot_at_expiration, 0)
    return payoff - premium_paid


def short_put_profit(strike: float, spot_at_expiration: float, premium_received: float) -> float:
    """Profit from writing (selling) a put. Profit = Premium - MAX(Strike-Spot,0)"""
    payoff_to_buyer = max(strike - spot_at_expiration, 0)
    return premium_received - payoff_to_buyer


def straddle_profit(call_profit: float, put_profit: float) -> float:
    """Profit from a long straddle (buy 1 call + 1 put, same strike)."""
    return call_profit + put_profit


def straddle_breakeven(strike: float, call_premium: float, put_premium: float) -> tuple[float, float]:
    """Returns (breakeven_up, breakeven_down) for a long straddle."""
    return strike + call_premium + put_premium, strike - call_premium - put_premium


if __name__ == "__main__":
    print("Long call profit:", long_call_profit(strike=40.85, spot_at_expiration=50.0, premium_paid=1.35))
    print("Straddle breakeven:", straddle_breakeven(strike=40, call_premium=2.5, put_premium=2.0))
