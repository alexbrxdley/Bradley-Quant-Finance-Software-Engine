"""
Market data retrieval via yfinance, with local CSV caching (mirrors nba_data.py's
role in the Bradley Analytics Software Engine: the live data retrieval layer at
the top of the pipeline).
"""
import os
import json
from datetime import datetime
import pandas as pd

SETTINGS_PATH = os.path.join(os.path.dirname(__file__), "..", "..", "settings.json")
DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "data")


def load_settings() -> dict:
    with open(SETTINGS_PATH, "r") as f:
        return json.load(f)


def fetch_price_history(tickers: list[str], start: str, end: str | None = None, use_cache: bool = True) -> pd.DataFrame:
    """
    Fetch adjusted close price history for a list of tickers.
    Caches to data/{tickers}_{start}_{end}.csv so repeated runs don't re-hit the API.

    Requires internet access to Yahoo Finance -- run this locally, not in a
    sandboxed environment without network access.
    """
    end = end or datetime.today().strftime("%Y-%m-%d")
    cache_name = f"{'-'.join(sorted(tickers))}_{start}_{end}.csv".replace(":", "")
    cache_path = os.path.join(DATA_DIR, cache_name)

    if use_cache and os.path.exists(cache_path):
        return pd.read_csv(cache_path, index_col=0, parse_dates=True)

    import yfinance as yf  # imported lazily so the rest of the package works without it installed

    data = yf.download(tickers, start=start, end=end, auto_adjust=True)["Close"]
    if isinstance(data, pd.Series):
        data = data.to_frame(name=tickers[0])

    os.makedirs(DATA_DIR, exist_ok=True)
    data.to_csv(cache_path)
    return data


def compute_returns(price_df: pd.DataFrame) -> pd.DataFrame:
    """Daily simple returns from a price DataFrame."""
    return price_df.pct_change().dropna()


def annualize_returns_and_cov(returns_df: pd.DataFrame, periods_per_year: int = 252):
    """Annualized mean returns (vector) and covariance matrix from daily returns."""
    mean_returns = returns_df.mean() * periods_per_year
    cov_matrix = returns_df.cov() * periods_per_year
    return mean_returns.values, cov_matrix.values


if __name__ == "__main__":
    settings = load_settings()
    print("Loaded settings. Default tickers:", settings["default_tickers"])
    print("Run this file with internet access to actually fetch data, e.g.:")
    print("  prices = fetch_price_history(settings['default_tickers'], start='2023-01-01')")
