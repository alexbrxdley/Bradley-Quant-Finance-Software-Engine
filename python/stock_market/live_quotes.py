"""
Stock Market data layer: real prices via yfinance (free tier -- typically
15-20 min delayed, not true sub-second real-time; see README for the
real-time upgrade path via a paid data provider).

Supports a simple "refresh every N seconds" polling loop, which is what
gets you a dashboard that feels live without needing a paid streaming feed.
"""
import time
import pandas as pd


def get_live_quote(ticker: str) -> dict:
    """Current price snapshot for a single ticker (delayed per yfinance's free tier)."""
    import yfinance as yf
    t = yf.Ticker(ticker)
    info = t.fast_info
    return {
        "ticker": ticker,
        "last_price": info.get("lastPrice"),
        "previous_close": info.get("previousClose"),
        "day_high": info.get("dayHigh"),
        "day_low": info.get("dayLow"),
        "volume": info.get("lastVolume"),
        "market_cap": info.get("marketCap"),
    }


def get_multiple_quotes(tickers: list[str]) -> pd.DataFrame:
    """Current price snapshot for multiple tickers at once."""
    rows = [get_live_quote(t) for t in tickers]
    return pd.DataFrame(rows).set_index("ticker")


def poll_quotes(tickers: list[str], refresh_seconds: int = 60, n_refreshes: int = 5, on_update=None):
    """
    Polls quotes repeatedly, simulating a "live" dashboard without needing a
    paid streaming data feed. on_update(df) is called after each refresh --
    wire this to re-render your dashboard charts/tables.

    Requires internet access -- run this locally, not in a sandboxed environment.
    """
    for i in range(n_refreshes):
        df = get_multiple_quotes(tickers)
        if on_update:
            on_update(df)
        else:
            print(df)
        if i < n_refreshes - 1:
            time.sleep(refresh_seconds)


def get_price_history(ticker: str, period: str = "6mo", interval: str = "1d") -> pd.DataFrame:
    """Historical OHLCV data for trend analysis."""
    import yfinance as yf
    return yf.download(ticker, period=period, interval=interval, auto_adjust=True, progress=False)


if __name__ == "__main__":
    print("This module requires internet access to yfinance -- run it locally, e.g.:")
    print("  quote = get_live_quote('AAPL')")
    print("  history = get_price_history('AAPL', period='1y')")
