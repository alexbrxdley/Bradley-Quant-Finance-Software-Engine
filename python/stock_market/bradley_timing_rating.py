"""
Bradley Timing Rating: a composite score estimating whether current
conditions favor buying, holding, or selling a stock, based entirely on
statistics -- not news, sentiment, or any forward-looking prediction.

This is NOT a recommendation and does not predict future returns. It is a
transparent, formula-based summary of where the stock sits relative to its
own history and to the broader market right now. Every component is shown
alongside the final score so the reasoning is never a black box.

    BradleyTimingRating = 0.30 * ValuationScore
                         + 0.25 * MomentumScore
                         + 0.20 * MeanReversionScore
                         + 0.15 * VolatilityScore
                         + 0.10 * MacroContextScore

Each component is scored 0-100, where higher = more favorable for buying
(cheap, not overextended, not overheated) and lower = more favorable for
selling (expensive, overextended, overheated). The final composite maps to
a plain verdict: Strong Sell / Sell / Hold / Buy / Strong Buy.
"""
import numpy as np
import pandas as pd

from stock_market.trend_analysis import relative_strength_index, simple_moving_average, daily_returns, volatility


def _clip_score(x: float) -> float:
    """Keeps every component score inside the 0-100 band."""
    return float(np.clip(x, 0, 100))


def valuation_score(current_price: float, price_history: pd.Series) -> float:
    """
    Where does the CURRENT price sit within its own trailing 5-year (or
    however much history is available) range? Cheap relative to its own
    history scores high (favorable to buy); expensive relative to its own
    history scores low (favorable to sell). This is a price-based proxy for
    valuation -- a true P/E-based version needs trailing earnings data,
    which isn't always available for every ticker via free sources.
    """
    if price_history.empty:
        return 50.0
    percentile = (price_history < current_price).mean() * 100
    return _clip_score(100 - percentile)


def momentum_score(prices: pd.Series) -> float:
    """
    Combines RSI extremity and distance from the 52-week high. A stock at
    an all-time or 52-week high, or with an overbought RSI, scores low
    here (the classic "maybe it's too hot" signal). An oversold RSI or a
    price well off its highs scores high.
    """
    if len(prices) < 20:
        return 50.0
    rsi = relative_strength_index(prices).iloc[-1]
    rsi_score = _clip_score(100 - rsi) if not pd.isna(rsi) else 50.0

    window = prices.tail(252) if len(prices) >= 252 else prices
    high_52w = window.max()
    current = prices.iloc[-1]
    distance_from_high = (high_52w - current) / high_52w if high_52w > 0 else 0
    # 0% off high -> 0 score (as hot as it gets), 30%+ off high -> 100 score
    high_score = _clip_score(distance_from_high / 0.30 * 100)

    return _clip_score(0.6 * rsi_score + 0.4 * high_score)


def mean_reversion_score(prices: pd.Series, window: int = 50) -> float:
    """
    How many standard deviations is the current price from its own rolling
    mean? The same z-score logic used in pairs trading, applied to a single
    stock against its own recent history. Far above the mean scores low
    (favorable to sell); far below scores high (favorable to buy).
    """
    if len(prices) < window:
        return 50.0
    rolling_mean = simple_moving_average(prices, window).iloc[-1]
    rolling_std = prices.tail(window).std()
    if rolling_std == 0 or pd.isna(rolling_std):
        return 50.0
    z = (prices.iloc[-1] - rolling_mean) / rolling_std
    # z of +2 (2 std above mean) -> 0 score, z of -2 -> 100 score
    return _clip_score(50 - z * 25)


def volatility_score(prices: pd.Series) -> float:
    """
    Current realized volatility versus its own longer-run average. Sharply
    elevated volatility (a stock behaving more erratically than usual)
    scores low -- higher uncertainty, less favorable timing regardless of
    direction. This is a placeholder for a full GARCH-based version.
    """
    if len(prices) < 60:
        return 50.0
    recent_vol = volatility(prices.tail(21))
    longer_vol = volatility(prices)
    if longer_vol == 0 or pd.isna(longer_vol):
        return 50.0
    ratio = recent_vol / longer_vol
    # ratio of 1.0 (normal) -> 75, ratio of 2.0+ (double normal vol) -> 0
    return _clip_score(75 - (ratio - 1.0) * 75)


def macro_context_score(market_prices: pd.Series) -> float:
    """
    Is the BROADER MARKET itself frothy right now, not just this one stock?
    Reuses momentum_score against a market index series (e.g. the S&P 500)
    -- this is the "stats outside of the stock itself" component: a stock
    can look fine on its own while the whole market is stretched.
    """
    return momentum_score(market_prices)


def bradley_timing_rating(current_price: float, price_history: pd.Series,
                           market_index_history: pd.Series = None) -> dict:
    """
    Full composite. market_index_history (e.g. S&P 500 closing prices) is
    optional -- if not provided, macro context defaults to neutral (50)
    rather than skewing the score with a missing component.
    """
    v = valuation_score(current_price, price_history)
    m = momentum_score(price_history)
    r = mean_reversion_score(price_history)
    vol = volatility_score(price_history)
    macro = macro_context_score(market_index_history) if market_index_history is not None else 50.0

    composite = 0.30 * v + 0.25 * m + 0.20 * r + 0.15 * vol + 0.10 * macro

    if composite >= 75:
        verdict = "Strong Buy"
    elif composite >= 60:
        verdict = "Buy"
    elif composite >= 40:
        verdict = "Hold"
    elif composite >= 25:
        verdict = "Sell"
    else:
        verdict = "Strong Sell"

    return {
        "valuation_score": round(v, 1),
        "momentum_score": round(m, 1),
        "mean_reversion_score": round(r, 1),
        "volatility_score": round(vol, 1),
        "macro_context_score": round(macro, 1),
        "composite_score": round(composite, 1),
        "verdict": verdict,
    }


if __name__ == "__main__":
    # Mock price series for a quick sanity check (no internet needed)
    rng = np.random.default_rng(7)
    # A stock that's rallied hard and now sits near its high (should score low / Sell-leaning)
    hot_stock = pd.Series(100 * np.cumprod(1 + rng.normal(0.003, 0.018, 300)))
    result = bradley_timing_rating(hot_stock.iloc[-1], hot_stock)
    print("Hot/overextended stock:", result)

    # A stock that's dropped and is well off its highs (should score high / Buy-leaning)
    rng2 = np.random.default_rng(3)
    cold_stock = pd.Series(100 * np.cumprod(1 + rng2.normal(-0.002, 0.02, 300)))
    result2 = bradley_timing_rating(cold_stock.iloc[-1], cold_stock)
    print("Cold/oversold stock:", result2)
