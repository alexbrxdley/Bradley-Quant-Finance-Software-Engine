"""
Stock Trend Analysis: the standard technical-analysis indicators used to
study price trends -- moving averages, Bollinger Bands, RSI, and
cross-asset correlation.
"""
import numpy as np
import pandas as pd


def simple_moving_average(prices: pd.Series, window: int = 20) -> pd.Series:
    """SMA -- the average price over the last `window` periods, smooths out noise."""
    return prices.rolling(window=window).mean()


def exponential_moving_average(prices: pd.Series, span: int = 20) -> pd.Series:
    """EMA -- like SMA, but weights recent prices more heavily (reacts faster to new moves)."""
    return prices.ewm(span=span, adjust=False).mean()


def bollinger_bands(prices: pd.Series, window: int = 20, num_std: float = 2.0) -> dict:
    """
    Bollinger Bands: a moving average with bands `num_std` standard deviations
    above and below it. Price near the upper band suggests "expensive relative
    to recent range"; near the lower band suggests "cheap relative to recent range."
    """
    sma = simple_moving_average(prices, window)
    std = prices.rolling(window=window).std()
    return {"middle": sma, "upper": sma + num_std * std, "lower": sma - num_std * std}


def relative_strength_index(prices: pd.Series, window: int = 14) -> pd.Series:
    """
    RSI: a momentum oscillator from 0-100. Traditionally, RSI > 70 suggests
    "overbought" and RSI < 30 suggests "oversold" -- a rule of thumb, not a
    guarantee of future price direction.
    """
    delta = prices.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    avg_gain = gain.rolling(window=window).mean()
    avg_loss = loss.rolling(window=window).mean()
    rs = avg_gain / avg_loss
    return 100 - (100 / (1 + rs))


def daily_returns(prices: pd.Series) -> pd.Series:
    """Simple daily percentage returns."""
    return prices.pct_change().dropna()


def volatility(prices: pd.Series, periods_per_year: int = 252) -> float:
    """Annualized volatility (standard deviation of returns, scaled to a year)."""
    return daily_returns(prices).std() * np.sqrt(periods_per_year)


def correlation_matrix(price_df: pd.DataFrame) -> pd.DataFrame:
    """Correlation of daily returns across multiple tickers -- feeds the network diagram."""
    returns = price_df.pct_change().dropna()
    return returns.corr()


if __name__ == "__main__":
    # Mock price series for a quick sanity check (no internet needed)
    rng = np.random.default_rng(42)
    prices = pd.Series(100 * np.cumprod(1 + rng.normal(0.0005, 0.015, 250)))
    print("SMA(20) last value:", round(simple_moving_average(prices, 20).iloc[-1], 2))
    print("RSI(14) last value:", round(relative_strength_index(prices, 14).iloc[-1], 2))
    print("Annualized volatility:", round(volatility(prices), 4))


def macd(prices: pd.Series, fast_span: int = 12, slow_span: int = 26, signal_span: int = 9) -> dict:
    """
    MACD (Moving Average Convergence Divergence) -- one of the most
    widely used momentum indicators, built entirely from two EMAs
    already defined above rather than a new calculation approach:
    MACD line = fast EMA - slow EMA (12 & 26 day are the standard
    convention), signal line = a 9-day EMA of the MACD line itself,
    and the histogram (their difference) is what most chart readers
    actually watch -- a MACD line crossing above its signal line
    (histogram flips positive) is read as bullish momentum building,
    crossing below as bearish.
    """
    fast_ema = exponential_moving_average(prices, fast_span)
    slow_ema = exponential_moving_average(prices, slow_span)
    macd_line = fast_ema - slow_ema
    signal_line = exponential_moving_average(macd_line, signal_span)
    histogram = macd_line - signal_line
    return {
        "macd_line": macd_line,
        "signal_line": signal_line,
        "histogram": histogram,
    }
