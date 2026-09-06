"""
Global visual style for every Bradley Quant chart: white text/lines on a
transparent background (so charts sit cleanly on the dark GitHub Pages theme,
matching the Bradley Analytics branding), plus a shared color palette.
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
import numpy as np

# Brand palette (default / "regular color" mode)
NAVY = "#1F3864"
GOLD = "#B8860B"
GOLD_LIGHT = "#F5D370"
STEEL_BLUE = "#4A6FA5"
WHITE = "#FFFFFF"
PALETTE = [NAVY, GOLD, STEEL_BLUE, "#7A9E9F", "#C08497", "#6B4E71"]

# Robinhood's brand green/red, used instead of generic traffic-light colors
# wherever a chart shows gains/losses in "redgreen" mode.
ROBINHOOD_GREEN = "#00C805"
ROBINHOOD_RED = "#FF5000"

# Green-to-red diverging colormap for the "color-coded" mode
REDGREEN_CMAP = "RdYlGn"

GOLD_GRADIENT_CMAP = mcolors.LinearSegmentedColormap.from_list("gold_gradient", [GOLD, GOLD_LIGHT])


def apply_white_transparent_style(fig, ax_list=None):
    """
    Makes a figure + its axes white-on-transparent: transparent figure/axes
    background, white text, white gridlines at low alpha, no border/frame
    around the plot area (spines hidden entirely for a cleaner, open look).
    Call this on every chart right before saving.
    """
    fig.patch.set_alpha(0.0)
    axes = ax_list if ax_list is not None else fig.get_axes()
    for ax in axes:
        ax.patch.set_alpha(0.0)
        ax.title.set_color(WHITE)
        ax.xaxis.label.set_color(WHITE)
        ax.yaxis.label.set_color(WHITE)
        ax.tick_params(colors=WHITE, which="both")
        for spine in ax.spines.values():
            spine.set_visible(False)
        ax.grid(alpha=0.15, color=WHITE)
        legend = ax.get_legend()
        if legend:
            legend.get_frame().set_alpha(0.0)
            for text in legend.get_texts():
                text.set_color(WHITE)


def new_figure(figsize=(8, 5), n_axes=1, **subplot_kwargs):
    """Standard figure/axes creation, pre-styled."""
    fig, ax = plt.subplots(figsize=figsize, **subplot_kwargs) if n_axes == 1 else \
        plt.subplots(1, n_axes, figsize=figsize, **subplot_kwargs)
    return fig, ax


def _abbreviate_money(x: float) -> str:
    """500000 -> $500k, 7000000 -> $7m, 700 -> $700. Used by both axis ticks and data labels."""
    sign = "-" if x < 0 else ""
    x = abs(x)
    if x >= 1_000_000:
        return f"{sign}${x / 1_000_000:g}m"
    if x >= 1_000:
        return f"{sign}${x / 1_000:g}k"
    return f"{sign}${x:,.0f}"


def _smart_number(x: float) -> str:
    """1.0 -> 1, 1.5 -> 1.5, 2.0 -> 2 -- strips trailing zeros a whole number doesn't need."""
    if x == int(x):
        return f"{int(x):,}"
    return f"{x:,g}"


def format_currency_axis(ax, axis: str = "y"):
    """Formats an axis's tick labels as abbreviated currency: 500000 -> $500k, 7000000 -> $7m."""
    from matplotlib.ticker import FuncFormatter
    formatter = FuncFormatter(lambda x, _: _abbreviate_money(x))
    (ax.yaxis if axis == "y" else ax.xaxis).set_major_formatter(formatter)


def format_percent_axis(ax, axis: str = "y", already_scaled: bool = False):
    """
    Formats an axis's tick labels as a percentage, with no unnecessary
    trailing zeros (7% not 7.0%, but 7.5% keeps its needed decimal).
    already_scaled=False (default): values are fractions like 0.06 -> shown as 6%
    already_scaled=True: values are already 0-100 like 6 -> shown as 6%
    Use for any axis whose values are rates, returns, or ratios.
    """
    from matplotlib.ticker import FuncFormatter
    if already_scaled:
        formatter = FuncFormatter(lambda x, _: f"{_smart_number(round(x, 1))}%")
    else:
        formatter = FuncFormatter(lambda x, _: f"{_smart_number(round(x * 100, 1))}%")
    (ax.yaxis if axis == "y" else ax.xaxis).set_major_formatter(formatter)


def format_smart_axis(ax, axis: str = "y"):
    """Plain numeric axis with no unnecessary trailing zeros: 1.0 -> 1, 1.5 stays 1.5."""
    from matplotlib.ticker import FuncFormatter
    (ax.yaxis if axis == "y" else ax.xaxis).set_major_formatter(FuncFormatter(lambda x, _: _smart_number(x)))


def add_gradient_bars(ax, positions, values, width=0.7, bottom=0.0, orientation="vertical", zorder=1):
    """
    Draws bars filled with a real gold gradient (dark gold -> light gold)
    instead of a flat color -- used wherever GOLD is the secondary/accent
    bar color. Returns nothing; draws directly onto ax.
    """
    for pos, val in zip(positions, values):
        lo, hi = (bottom, val) if val >= bottom else (val, bottom)
        grad = np.linspace(0, 1, 256).reshape(-1, 1)
        if orientation == "vertical":
            extent = [pos - width / 2, pos + width / 2, lo, hi]
            origin = "lower" if val >= bottom else "upper"
        else:
            extent = [lo, hi, pos - width / 2, pos + width / 2]
            grad = grad.reshape(1, -1)
            origin = "lower"
        ax.imshow(grad, extent=extent, aspect="auto", cmap=GOLD_GRADIENT_CMAP,
                  origin=origin, zorder=zorder)


def add_bar_labels(ax, bars, formatter=None, color=WHITE, fontsize=9):
    """
    Adds a data label above/beside each bar showing its value. formatter is
    a function taking the raw value and returning display text (e.g.
    _abbreviate_money or _smart_number) -- defaults to smart plain numbers.
    """
    formatter = formatter or _smart_number
    for bar in bars:
        height = bar.get_height()
        ax.annotate(formatter(height), xy=(bar.get_x() + bar.get_width() / 2, height),
                    xytext=(0, 4), textcoords="offset points", ha="center", va="bottom",
                    color=color, fontsize=fontsize)

