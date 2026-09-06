"""
Green-to-red color coding: maps a value to a color based on where it falls
relative to defined thresholds (or a continuous normalized scale), used for
both the "color-coded" chart variant and the color-coded table variant.
"""
import matplotlib as mpl
import matplotlib.colors as mcolors

CMAP = mpl.colormaps["RdYlGn"]


def value_to_color(value: float, vmin: float, vmax: float, higher_is_better: bool = True) -> str:
    """
    Maps a value to a hex color on a continuous red->yellow->green scale.
    higher_is_better=False flips the scale (e.g. for debt or DTI, where LOWER is good).
    """
    norm = (value - vmin) / (vmax - vmin) if vmax != vmin else 0.5
    norm = max(0.0, min(1.0, norm))
    if not higher_is_better:
        norm = 1 - norm
    r, g, b, a = CMAP(norm)
    return mcolors.to_hex((r, g, b, a))


def threshold_color(value: float, thresholds: list[tuple[float, str]], higher_is_better: bool = True) -> str:
    """
    Discrete threshold-based coloring, e.g. for DTI:
      thresholds = [(0.36, "green"), (0.43, "gold"), (float('inf'), "red")]
    Returns the color for the first threshold the value falls under.
    """
    ordered = thresholds if higher_is_better else list(reversed(thresholds))
    for cutoff, color in thresholds:
        if value <= cutoff:
            return color
    return thresholds[-1][1]


# Robinhood-style traffic-light hex colors, used directly when a discrete (not continuous) look is wanted
GREEN = "#00C805"
YELLOW = "#DAA520"
RED = "#FF5000"
