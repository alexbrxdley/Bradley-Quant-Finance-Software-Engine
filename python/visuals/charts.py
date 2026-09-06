"""
Bradley Quant Visualization Engine.

~20 genuinely distinct chart mechanisms (mapped from the Bradley Analytics
visualization library), each:
  - rendered white-on-transparent (style.py)
  - available in "default" (brand palette) or "redgreen" (color-coded,
    green=good/red=bad) color mode
  - saved as its own PNG in visualizations/, so any subset can later be
    combined into a dashboard by dashboard.py

Not every chart type applies to every kind of financial data (the court-based
maps from the basketball library have no financial analog, for instance) --
this engine covers every category that DOES apply, generalized so new metrics
can plug into any chart type that fits their data shape.
"""
import os
import numpy as np
import matplotlib.pyplot as plt
import matplotlib as mpl

from visuals.style import (apply_white_transparent_style, PALETTE, NAVY, GOLD, GOLD_LIGHT, WHITE, REDGREEN_CMAP,
                            format_currency_axis, format_percent_axis, format_smart_axis,
                            add_gradient_bars, add_bar_labels, _abbreviate_money, _smart_number)
from visuals.colorcoding import GREEN, RED, YELLOW, value_to_color

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "visualizations")


def _save(fig, filename: str) -> str:
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    path = os.path.join(OUTPUT_DIR, filename)
    fig.savefig(path, dpi=150, bbox_inches="tight", transparent=True)
    plt.close(fig)
    return path


def _palette(color_mode: str, n: int):
    if color_mode == "redgreen":
        cmap = mpl.colormaps[REDGREEN_CMAP]
        return [cmap(i / max(n - 1, 1)) for i in range(n)]
    return [PALETTE[i % len(PALETTE)] for i in range(n)]


# ---------------------------------------------------------------------------
# 1. Bar Chart
# ---------------------------------------------------------------------------
def bar_chart(labels: list[str], values: list[float], title: str, ylabel: str = "",
              color_mode: str = "default", filename: str = "bar_chart.png") -> str:
    fig, ax = plt.subplots(figsize=(8, 5))
    colors = _palette(color_mode, len(labels))
    x = np.arange(len(labels))
    for xi, val, color in zip(x, values, colors):
        if color == GOLD:
            add_gradient_bars(ax, [xi], [val])
        else:
            ax.bar(xi, val, color=color, width=0.7)
        ax.annotate(_smart_number(val), xy=(xi, val), xytext=(0, 4), textcoords="offset points",
                    ha="center", va="bottom", color=WHITE, fontsize=9)
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_title(title)
    ax.set_ylabel(ylabel)
    if values:
        top = max(values)
        bottom_val = min(min(values), 0)
        headroom = (top - bottom_val) * 0.12 or 1
        ax.set_ylim(bottom_val, top + headroom)
    plt.xticks(rotation=20, ha="right")
    apply_white_transparent_style(fig)
    return _save(fig, filename)


# ---------------------------------------------------------------------------
# 2. Scatter Plot (risk vs. return, e.g. across assets)
# ---------------------------------------------------------------------------
def scatter_plot(x: list[float], y: list[float], labels: list[str], title: str,
                  xlabel: str, ylabel: str, color_mode: str = "default",
                  filename: str = "scatter_plot.png") -> str:
    fig, ax = plt.subplots(figsize=(8, 5))
    colors = _palette(color_mode, len(x))
    ax.scatter(x, y, c=colors, s=90, edgecolors=WHITE, linewidths=0.8)
    for xi, yi, label in zip(x, y, labels):
        ax.annotate(label, (xi, yi), textcoords="offset points", xytext=(6, 6), color=WHITE, fontsize=9)
    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    apply_white_transparent_style(fig)
    return _save(fig, filename)


# ---------------------------------------------------------------------------
# 3. Line / Trend Chart
# ---------------------------------------------------------------------------
def line_trend_chart(x: list, series: dict, title: str, xlabel: str, ylabel: str,
                      filled: bool = True, color_mode: str = "default",
                      filename: str = "line_trend.png") -> str:
    """series: dict of {label: [values]} -- supports multiple overlaid lines."""
    fig, ax = plt.subplots(figsize=(8, 5))
    colors = _palette(color_mode, len(series))
    for (label, values), color in zip(series.items(), colors):
        ax.plot(x, values, label=label, color=color, linewidth=2)
        if filled and len(series) == 1:
            ax.fill_between(x, values, alpha=0.15, color=color)
    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    if len(series) > 1:
        ax.legend()
    apply_white_transparent_style(fig)
    return _save(fig, filename)


# ---------------------------------------------------------------------------
# 4. Slope Chart (before -> after)
# ---------------------------------------------------------------------------
def slope_chart(labels: list[str], before: list[float], after: list[float], title: str,
                 before_label: str = "Before", after_label: str = "After",
                 color_mode: str = "default", filename: str = "slope_chart.png") -> str:
    fig, ax = plt.subplots(figsize=(6, 6))
    colors = _palette(color_mode, len(labels))
    for b, a, label, color in zip(before, after, labels, colors):
        ax.plot([0, 1], [b, a], marker="o", color=color, linewidth=2)
        ax.annotate(f"{label}: {b:,.0f}", (0, b), textcoords="offset points", xytext=(-10, 0),
                    ha="right", color=WHITE, fontsize=9)
        ax.annotate(f"{label}: {a:,.0f}", (1, a), textcoords="offset points", xytext=(10, 0),
                    ha="left", color=WHITE, fontsize=9)
    ax.set_xticks([0, 1])
    ax.set_xticklabels([before_label, after_label])
    ax.set_xlim(-0.5, 1.5)
    ax.set_title(title)
    apply_white_transparent_style(fig)
    return _save(fig, filename)


# ---------------------------------------------------------------------------
# 5. Dot Plot (Cleveland-style leaderboard)
# ---------------------------------------------------------------------------
def dot_plot(labels: list[str], values: list[float], title: str, xlabel: str = "",
             color_mode: str = "default", filename: str = "dot_plot.png") -> str:
    fig, ax = plt.subplots(figsize=(8, 5))
    order = np.argsort(values)
    labels_sorted = [labels[i] for i in order]
    values_sorted = [values[i] for i in order]
    colors = _palette(color_mode, len(values_sorted))
    ax.hlines(y=labels_sorted, xmin=0, xmax=values_sorted, color=WHITE, alpha=0.3, linewidth=1)
    ax.scatter(values_sorted, labels_sorted, color=colors, s=100, zorder=3)
    for val, lab in zip(values_sorted, labels_sorted):
        ax.annotate(_smart_number(val), xy=(val, lab), xytext=(8, 0), textcoords="offset points",
                    ha="left", va="center", color=WHITE, fontsize=9)
    ax.set_title(title)
    ax.set_xlabel(xlabel)
    apply_white_transparent_style(fig)
    return _save(fig, filename)


# ---------------------------------------------------------------------------
# 6. Waterfall Chart (how a total builds up / breaks down)
# ---------------------------------------------------------------------------
def waterfall_chart(labels: list[str], values: list[float], title: str,
                     color_mode: str = "default", filename: str = "waterfall.png") -> str:
    """
    values: sequential deltas (first entry can be a starting total, treated as
    a positive bar from 0). Positive = green/navy, negative = red/gold, in
    default mode all bars use the brand palette by sign.
    """
    fig, ax = plt.subplots(figsize=(9, 5))
    cumulative = 0
    x_positions = np.arange(len(labels))
    for i, (label, v) in enumerate(zip(labels, values)):
        start = cumulative
        cumulative += v
        if color_mode == "redgreen":
            color = GREEN if v >= 0 else RED
        else:
            color = NAVY if v >= 0 else GOLD
        bottom = start if v >= 0 else cumulative
        if color == GOLD:
            add_gradient_bars(ax, [i], [bottom + v], bottom=bottom)
        else:
            ax.bar(i, v, bottom=bottom, color=color)
        ax.text(i, max(start, cumulative) + abs(v) * 0.02, f"{v:+,.0f}", ha="center", color=WHITE, fontsize=8)
    ax.set_xticks(x_positions)
    ax.set_xticklabels(labels)
    ax.set_title(title)
    plt.xticks(rotation=20, ha="right")
    apply_white_transparent_style(fig)
    return _save(fig, filename)


# ---------------------------------------------------------------------------
# 7. Combo Chart (bars + line, shared axis)
# ---------------------------------------------------------------------------
def combo_chart(labels: list[str], bar_values: list[float], line_values: list[float],
                 title: str, bar_label: str, line_label: str,
                 color_mode: str = "default", filename: str = "combo_chart.png") -> str:
    fig, ax1 = plt.subplots(figsize=(8, 5))
    bar_color = NAVY if color_mode == "default" else GREEN
    line_color = GOLD if color_mode == "default" else RED
    ax1.bar(labels, bar_values, color=bar_color, label=bar_label)
    ax1.set_ylabel(bar_label, color=WHITE)
    ax2 = ax1.twinx()
    ax2.plot(labels, line_values, color=line_color, marker="o", linewidth=2, label=line_label)
    ax2.set_ylabel(line_label, color=WHITE)
    ax1.set_title(title)
    plt.xticks(rotation=20, ha="right")
    apply_white_transparent_style(fig, [ax1, ax2])
    return _save(fig, filename)


# ---------------------------------------------------------------------------
# 8. Tornado / Diverging Bar Chart
# ---------------------------------------------------------------------------
def tornado_chart(labels: list[str], values: list[float], title: str,
                   color_mode: str = "default", filename: str = "tornado.png") -> str:
    """values: signed deltas from a center baseline (e.g. actual - target)."""
    fig, ax = plt.subplots(figsize=(8, 5))
    y_positions = np.arange(len(labels))
    for yi, v in zip(y_positions, values):
        if color_mode == "redgreen":
            color = GREEN if v >= 0 else RED
        else:
            color = NAVY if v >= 0 else GOLD
        if color == GOLD:
            add_gradient_bars(ax, [yi], [v], orientation="horizontal")
        else:
            ax.barh(yi, v, color=color)
        ax.annotate(_smart_number(v), xy=(v, yi), xytext=(4 if v >= 0 else -4, 0),
                    textcoords="offset points", ha="left" if v >= 0 else "right", va="center",
                    color=WHITE, fontsize=9)
    ax.set_yticks(y_positions)
    ax.set_yticklabels(labels)
    ax.axvline(0, color=WHITE, linewidth=1)
    ax.set_title(title)
    if all(abs(v) < 1e-9 for v in values):
        # All-zero deltas render as an essentially invisible chart (auto-scaled
        # axis with no visible bars) -- fix the range and label it explicitly
        # instead of leaving a confusing blank plot.
        ax.set_xlim(-1, 1)
        ax.text(0, 0.5, "No difference between options", transform=ax.transAxes,
                ha="center", va="center", color=WHITE, fontsize=10, style="italic", alpha=0.8)
    apply_white_transparent_style(fig)
    return _save(fig, filename)


# ---------------------------------------------------------------------------
# 9. Histogram
# ---------------------------------------------------------------------------
def histogram(values: list[float], title: str, xlabel: str, bins: int = 30,
              color_mode: str = "default", filename: str = "histogram.png") -> str:
    fig, ax = plt.subplots(figsize=(8, 5))
    color = NAVY if color_mode == "default" else GREEN
    ax.hist(values, bins=bins, color=color, edgecolor=WHITE, alpha=0.85)
    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.set_ylabel("Frequency")
    apply_white_transparent_style(fig)
    return _save(fig, filename)


# ---------------------------------------------------------------------------
# 10. Box Plot / Violin Plot
# ---------------------------------------------------------------------------
def box_plot(data_by_label: dict, title: str, ylabel: str, violin: bool = False,
             color_mode: str = "default", filename: str = "box_plot.png") -> str:
    fig, ax = plt.subplots(figsize=(8, 5))
    labels = list(data_by_label.keys())
    data = list(data_by_label.values())
    colors = _palette(color_mode, len(labels))
    if violin:
        parts = ax.violinplot(data, showmeans=True)
        for pc, color in zip(parts["bodies"], colors):
            pc.set_facecolor(color)
            pc.set_alpha(0.6)
    else:
        bp = ax.boxplot(data, patch_artist=True, tick_labels=labels)
        for patch, color in zip(bp["boxes"], colors):
            patch.set_facecolor(color)
            patch.set_alpha(0.7)
    if violin:
        ax.set_xticks(range(1, len(labels) + 1))
        ax.set_xticklabels(labels)
    ax.set_title(title)
    ax.set_ylabel(ylabel)
    apply_white_transparent_style(fig)
    return _save(fig, filename)


# ---------------------------------------------------------------------------
# 11. Density Plot (KDE)
# ---------------------------------------------------------------------------
def density_plot(values: list[float], title: str, xlabel: str,
                  color_mode: str = "default", filename: str = "density_plot.png") -> str:
    from scipy.stats import gaussian_kde
    fig, ax = plt.subplots(figsize=(8, 5))
    color = NAVY if color_mode == "default" else GREEN
    values = np.array(values)
    kde = gaussian_kde(values)
    x_range = np.linspace(values.min(), values.max(), 300)
    ax.plot(x_range, kde(x_range), color=color, linewidth=2)
    ax.fill_between(x_range, kde(x_range), alpha=0.2, color=color)
    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.set_ylabel("Density")
    apply_white_transparent_style(fig)
    return _save(fig, filename)


# ---------------------------------------------------------------------------
# 12. Cumulative Distribution Plot
# ---------------------------------------------------------------------------
def cumulative_distribution_plot(values: list[float], title: str, xlabel: str,
                                  color_mode: str = "default",
                                  filename: str = "cumulative_dist.png") -> str:
    fig, ax = plt.subplots(figsize=(8, 5))
    color = NAVY if color_mode == "default" else GREEN
    sorted_vals = np.sort(values)
    cum_pct = np.arange(1, len(sorted_vals) + 1) / len(sorted_vals)
    ax.plot(sorted_vals, cum_pct, color=color, linewidth=2)
    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.set_ylabel("Cumulative Probability")
    apply_white_transparent_style(fig)
    return _save(fig, filename)


# ---------------------------------------------------------------------------
# 13. Radar / Spider Chart
# ---------------------------------------------------------------------------
def radar_chart(categories: list[str], series: dict, title: str, color_mode: str = "default",
                 scale_max: float = 100, filename: str = "radar_chart.png") -> str:
    """
    series: dict of {label: [values]} on a 0-100 (or any consistent) scale.

    In "redgreen" mode with a SINGLE series (the common diagnostic case, e.g.
    a financial health scorecard), this renders as a per-axis colored radial
    bar chart instead of a single-color polygon -- each spoke is colored by
    its OWN value (red=weak, green=strong), so you can see exactly which
    axis is the problem at a glance, the same way the color-coded table does.
    With multiple series (comparing two entities), it stays a polygon
    overlay, since per-axis diagnostic coloring doesn't apply to a comparison.
    """
    n = len(categories)
    angles = [i / n * 2 * np.pi for i in range(n)]

    fig, ax = plt.subplots(figsize=(6, 6), subplot_kw=dict(polar=True))

    if color_mode == "redgreen" and len(series) == 1:
        values = list(next(iter(series.values())))
        colors = [value_to_color(v, 0, scale_max, higher_is_better=True) for v in values]
        width = 2 * np.pi / n * 0.85
        ax.bar(angles, values, width=width, color=colors, edgecolor=WHITE, linewidth=1, alpha=0.9)
    else:
        colors = _palette(color_mode, len(series))
        closed_angles = angles + angles[:1]
        for (label, values), color in zip(series.items(), colors):
            vals = list(values) + [values[0]]
            ax.plot(closed_angles, vals, color=color, linewidth=2, label=label)
            ax.fill(closed_angles, vals, color=color, alpha=0.2)
        if len(series) > 1:
            legend = ax.legend(loc="upper right", bbox_to_anchor=(1.3, 1.1))
            legend.get_frame().set_alpha(0.0)
            for text in legend.get_texts():
                text.set_color(WHITE)

    ax.set_xticks(angles)
    ax.set_xticklabels(categories, color=WHITE, fontsize=9)
    ax.set_title(title, color=WHITE, pad=20)
    ax.tick_params(colors=WHITE)
    for spine in ax.spines.values():
        spine.set_color(WHITE)
        spine.set_alpha(0.5)
    fig.patch.set_alpha(0.0)
    ax.patch.set_alpha(0.0)
    ax.grid(alpha=0.2, color=WHITE)
    return _save(fig, filename)


# ---------------------------------------------------------------------------
# 18. Small Multiples
# ---------------------------------------------------------------------------
def small_multiples(x: list, series: dict, title: str, color_mode: str = "default",
                     filename: str = "small_multiples.png") -> str:
    """series: dict of {label: [values]} -- one mini line chart per entry."""
    n = len(series)
    cols = min(n, 3)
    rows = (n + cols - 1) // cols
    fig, axes = plt.subplots(rows, cols, figsize=(4 * cols, 3 * rows))
    axes = np.array(axes).reshape(-1)
    colors = _palette(color_mode, n)
    for ax, (label, values), color in zip(axes, series.items(), colors):
        ax.plot(x, values, color=color, linewidth=2)
        ax.set_title(label, fontsize=10)
    for ax in axes[n:]:
        ax.axis("off")
    fig.suptitle(title, color=WHITE)
    apply_white_transparent_style(fig, [a for a in axes[:n]])
    return _save(fig, filename)


# ---------------------------------------------------------------------------
# 20. Calendar Heat Map
# ---------------------------------------------------------------------------
def calendar_heatmap(dates: list, values: list[float], title: str,
                      color_mode: str = "default", filename: str = "calendar_heatmap.png") -> str:
    """dates: list of datetime.date, values: matching list of daily values."""
    import pandas as pd
    fig, ax = plt.subplots(figsize=(10, 3))
    df = pd.DataFrame({"date": pd.to_datetime(dates), "value": values})
    df["week"] = df["date"].dt.isocalendar().week
    df["weekday"] = df["date"].dt.weekday
    pivot = df.pivot_table(index="weekday", columns="week", values="value", aggfunc="mean")
    cmap = REDGREEN_CMAP if color_mode == "redgreen" else "Blues"
    im = ax.imshow(pivot, aspect="auto", cmap=cmap)
    ax.set_yticks(range(7))
    ax.set_yticklabels(["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"])
    ax.set_title(title)
    cbar = fig.colorbar(im, ax=ax, shrink=0.7)
    cbar.ax.yaxis.set_tick_params(color=WHITE)
    plt.setp(cbar.ax.get_yticklabels(), color=WHITE)
    apply_white_transparent_style(fig)
    return _save(fig, filename)


# ---------------------------------------------------------------------------
# 21. Network / Relationship Diagram (e.g. correlation network between assets)
# ---------------------------------------------------------------------------
def network_diagram(labels: list[str], adjacency: np.ndarray, title: str, threshold: float = 0.3,
                     color_mode: str = "default", filename: str = "network_diagram.png") -> str:
    """adjacency: symmetric matrix of relationship strength (e.g. correlation)."""
    n = len(labels)
    angles = np.linspace(0, 2 * np.pi, n, endpoint=False)
    xs, ys = np.cos(angles), np.sin(angles)

    fig, ax = plt.subplots(figsize=(7, 7))
    for i in range(n):
        for j in range(i + 1, n):
            strength = adjacency[i, j]
            if abs(strength) >= threshold:
                if color_mode == "redgreen":
                    color = GREEN if strength > 0 else RED
                else:
                    color = GOLD if strength > 0 else NAVY
                ax.plot([xs[i], xs[j]], [ys[i], ys[j]], color=color, alpha=min(abs(strength), 1.0),
                        linewidth=1 + 3 * abs(strength))
    ax.scatter(xs, ys, s=300, color=NAVY if color_mode == "default" else GREEN, zorder=3,
               edgecolors=WHITE)
    for x, y, label in zip(xs, ys, labels):
        ax.annotate(label, (x, y), ha="center", va="center", color=WHITE, fontsize=9, zorder=4)
    ax.set_title(title)
    ax.axis("off")
    fig.patch.set_alpha(0.0)
    ax.title.set_color(WHITE)
    return _save(fig, filename)


# ---------------------------------------------------------------------------
# 22. Sankey / Flow Diagram (the money-flow chart) -- custom-built, since
#     matplotlib's built-in Sankey class can't cleanly handle multi-level
#     trees like Income -> Taxes/Take-Home -> Needs/Wants/Savings.
# ---------------------------------------------------------------------------
def sankey_diagram(flows: list[tuple], title: str, color_mode: str = "default",
                    filename: str = "sankey.png") -> str:
    """
    flows: list of (source_label, target_label, value) tuples forming a TREE
    (each target has exactly one source), e.g.
      [("Gross Income", "Taxes", 2000), ("Gross Income", "Take-Home", 4000),
       ("Take-Home", "Needs", 2000), ("Take-Home", "Wants", 1200),
       ("Take-Home", "Savings", 800)]
    """
    import matplotlib.patches as mpatches
    from matplotlib.path import Path

    # Build tree structure: node -> list of (child, value), and node depths via BFS
    children = {}
    incoming_value = {}
    all_nodes = set()
    for s, t, v in flows:
        children.setdefault(s, []).append((t, v))
        incoming_value[t] = v
        all_nodes.add(s)
        all_nodes.add(t)
    roots = [n for n in all_nodes if n not in incoming_value]

    depth = {}
    order_at_depth = {}
    queue = [(r, 0) for r in roots]
    while queue:
        node, d = queue.pop(0)
        depth[node] = d
        order_at_depth.setdefault(d, []).append(node)
        for child, _ in children.get(node, []):
            queue.append((child, d + 1))

    max_depth = max(depth.values())
    fig, ax = plt.subplots(figsize=(3 * (max_depth + 1) + 3, 6))

    node_x = {n: depth[n] for n in all_nodes}
    node_total = {n: (incoming_value.get(n) or sum(v for _, v in children.get(n, []))) for n in all_nodes}
    max_total = max(node_total.values())

    # Vertically stack nodes at each depth level, height proportional to value
    node_y_top = {}
    for d, nodes in order_at_depth.items():
        y = 0
        gap = max_total * 0.15
        for n in nodes:
            node_y_top[n] = y
            y += node_total[n] + gap

    box_width = 0.5
    colors = _palette(color_mode, len(all_nodes))
    node_color = {n: colors[i % len(colors)] for i, n in enumerate(all_nodes)}

    # Draw node boxes
    for n in all_nodes:
        x, y_top, h = node_x[n], node_y_top[n], node_total[n]
        rect = mpatches.FancyBboxPatch((x - box_width / 2, y_top), box_width, h,
                                        boxstyle="round,pad=0.02", linewidth=1.2,
                                        edgecolor=WHITE, facecolor=node_color[n], alpha=0.9)
        ax.add_patch(rect)
        ax.text(x, y_top + h / 2, f"{n}\n{node_total[n]:,.0f}", ha="center", va="center",
                color=WHITE, fontsize=9, fontweight="bold")

    # Draw flow bands (bezier curves) from each source's right edge to each target's left edge
    for s in all_nodes:
        kids = children.get(s, [])
        s_x = node_x[s] + box_width / 2
        cursor = node_y_top[s]
        for target, value in kids:
            t_x = node_x[target] - box_width / 2
            t_y_top = node_y_top[target]
            band_color = node_color[s]
            y0_bottom, y0_top = cursor, cursor + value
            y1_bottom, y1_top = t_y_top, t_y_top + node_total[target]
            cursor += value

            verts = [
                (s_x, y0_bottom), (s_x + (t_x - s_x) * 0.5, y0_bottom), (t_x - (t_x - s_x) * 0.5, y1_bottom), (t_x, y1_bottom),
                (t_x, y1_top), (t_x - (t_x - s_x) * 0.5, y1_top), (s_x + (t_x - s_x) * 0.5, y0_top), (s_x, y0_top),
                (s_x, y0_bottom),
            ]
            codes = [Path.MOVETO, Path.CURVE4, Path.CURVE4, Path.CURVE4,
                     Path.LINETO, Path.CURVE4, Path.CURVE4, Path.CURVE4, Path.CLOSEPOLY]
            path = Path(verts, codes)
            patch = mpatches.PathPatch(path, facecolor=band_color, edgecolor="none", alpha=0.4)
            ax.add_patch(patch)

    ax.set_xlim(-0.6, max_depth + 0.6)
    ax.set_ylim(-max_total * 0.1, max(node_y_top[n] + node_total[n] for n in all_nodes) + max_total * 0.1)
    ax.axis("off")
    ax.set_title(title, color=WHITE, fontsize=13, pad=14)
    fig.patch.set_alpha(0.0)
    return _save(fig, filename)


# ---------------------------------------------------------------------------
# 23. Bump Chart (rank over time)
# ---------------------------------------------------------------------------
def bump_chart(x: list, rank_series: dict, title: str, color_mode: str = "default",
               filename: str = "bump_chart.png") -> str:
    """rank_series: dict of {label: [rank at each x, 1=best]}"""
    fig, ax = plt.subplots(figsize=(8, 5))
    colors = _palette(color_mode, len(rank_series))
    for (label, ranks), color in zip(rank_series.items(), colors):
        ax.plot(x, ranks, marker="o", color=color, linewidth=2, label=label)
    ax.invert_yaxis()
    ax.set_yticks(range(1, max(max(r) for r in rank_series.values()) + 1))
    ax.set_title(title)
    ax.set_ylabel("Rank")
    ax.legend()
    apply_white_transparent_style(fig)
    return _save(fig, filename)


# ---------------------------------------------------------------------------
# 24. Layered Hybrid (radar + trend combined)
# ---------------------------------------------------------------------------
def layered_hybrid(categories: list[str], radar_values: list[float], trend_x: list,
                    trend_values: list[float], title: str, color_mode: str = "default",
                    filename: str = "layered_hybrid.png") -> str:
    color = NAVY if color_mode == "default" else GREEN
    fig = plt.figure(figsize=(12, 5))

    ax1 = fig.add_subplot(1, 2, 1, polar=True)
    n = len(categories)
    angles = [i / n * 2 * np.pi for i in range(n)] + [0]
    vals = radar_values + [radar_values[0]]
    ax1.plot(angles, vals, color=color, linewidth=2)
    ax1.fill(angles, vals, color=color, alpha=0.2)
    ax1.set_xticks(angles[:-1])
    ax1.set_xticklabels(categories, color=WHITE, fontsize=8)
    ax1.tick_params(colors=WHITE)
    ax1.set_title("Profile", color=WHITE)
    ax1.patch.set_alpha(0.0)
    ax1.grid(alpha=0.2, color=WHITE)

    ax2 = fig.add_subplot(1, 2, 2)
    ax2.plot(trend_x, trend_values, color=color, linewidth=2)
    ax2.fill_between(trend_x, trend_values, alpha=0.15, color=color)
    ax2.set_title("Trend", color=WHITE)
    apply_white_transparent_style(fig, [ax2])

    fig.suptitle(title, color=WHITE, fontsize=14)
    fig.patch.set_alpha(0.0)
    return _save(fig, filename)


# ---------------------------------------------------------------------------
# 27. "Impact Clock" (values mapped onto a 24-hour clock face)
# ---------------------------------------------------------------------------
def impact_clock(hours: list[int], values: list[float], title: str,
                  color_mode: str = "default", filename: str = "impact_clock.png") -> str:
    fig, ax = plt.subplots(figsize=(7, 7), subplot_kw=dict(polar=True))
    angles = [h / 24 * 2 * np.pi for h in hours]
    colors = _palette(color_mode, len(hours))
    bars = ax.bar(angles, values, width=2 * np.pi / 24 * 0.9, color=NAVY if color_mode == "default" else None)
    if color_mode == "redgreen":
        cmap = mpl.colormaps[REDGREEN_CMAP]
        norm_vals = (np.array(values) - min(values)) / (max(values) - min(values) + 1e-9)
        for bar, nv in zip(bars, norm_vals):
            bar.set_color(cmap(nv))
    ax.set_theta_zero_location("N")
    ax.set_theta_direction(-1)
    ax.set_xticks([i / 24 * 2 * np.pi for i in range(0, 24, 3)])
    ax.set_xticklabels([f"{h:02d}:00" for h in range(0, 24, 3)], color=WHITE, fontsize=8)
    ax.tick_params(colors=WHITE)
    ax.set_title(title, color=WHITE, pad=20)
    fig.patch.set_alpha(0.0)
    ax.patch.set_alpha(0.0)
    ax.grid(alpha=0.2, color=WHITE)
    return _save(fig, filename)


# ---------------------------------------------------------------------------
# 28. Momentum Chart (trend line highlighting up/down streaks)
# ---------------------------------------------------------------------------
def momentum_chart(x: list, values: list[float], title: str, ylabel: str = "",
                    color_mode: str = "default", filename: str = "momentum_chart.png") -> str:
    fig, ax = plt.subplots(figsize=(9, 5))
    values = np.array(values)
    up_color = GREEN if color_mode != "default" else NAVY
    down_color = RED if color_mode != "default" else GOLD
    for i in range(1, len(values)):
        color = up_color if values[i] >= values[i - 1] else down_color
        ax.plot(x[i - 1:i + 1], values[i - 1:i + 1], color=color, linewidth=2.5)
    ax.fill_between(x, values, values.min(), alpha=0.08, color=WHITE)
    ax.set_title(title)
    ax.set_ylabel(ylabel)
    apply_white_transparent_style(fig)
    return _save(fig, filename)


# ---------------------------------------------------------------------------
# 19. Head-to-Head comparison (rendered as a styled table -- see tables.py)
# ---------------------------------------------------------------------------
# See visuals/tables.py: head_to_head_table() and transparent_table()


# ---------------------------------------------------------------------------
# Backward-compatible helpers used by the original CLI options (1-25) --
# thin, purpose-built charts that predate the general engine above.
# ---------------------------------------------------------------------------
def plot_retirement_growth(yearly_balances: list[float], current_age: int,
                            filename: str = "retirement_growth.png") -> str:
    ages = [current_age + i for i in range(len(yearly_balances))]
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.plot(ages, yearly_balances, color=NAVY, linewidth=2)
    ax.fill_between(ages, yearly_balances, alpha=0.15, color=NAVY)
    ax.set_xlabel("Age")
    ax.set_ylabel("Account Balance")
    ax.set_title("Projected Retirement Account Growth")
    apply_white_transparent_style(fig)
    format_currency_axis(ax, "y")
    return _save(fig, filename)


def plot_amortization_balance(schedule: list[dict], filename: str = "amortization_balance.png") -> str:
    months = [row["month"] for row in schedule]
    balances = [row["balance"] for row in schedule]
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.plot(months, balances, color=NAVY, linewidth=2)
    ax.fill_between(months, balances, alpha=0.15, color=NAVY)
    ax.set_xlabel("Month")
    ax.set_ylabel("Remaining Balance")
    ax.set_title("Loan Amortization: Remaining Balance Over Time")
    apply_white_transparent_style(fig)
    format_currency_axis(ax, "y")
    return _save(fig, filename)


def plot_efficient_frontier(frontier: list[dict], filename: str = "efficient_frontier.png") -> str:
    vols = [p["volatility"] for p in frontier]
    rets = [p["expected_return"] for p in frontier]
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.plot(vols, rets, "o-", color=NAVY, markersize=4)
    ax.set_xlabel("Volatility (Standard Deviation)")
    ax.set_ylabel("Expected Return")
    ax.set_title("Classical Efficient Frontier")
    apply_white_transparent_style(fig)
    format_percent_axis(ax, "x")
    format_percent_axis(ax, "y")
    return _save(fig, filename)


def plot_option_payoff(strike: float, premium: float, option_type: str = "call", position: str = "long",
                        filename: str = "option_payoff.png") -> str:
    spot_range = np.linspace(strike * 0.5, strike * 1.5, 200)
    payoff = np.maximum(spot_range - strike, 0) if option_type == "call" else np.maximum(strike - spot_range, 0)
    profit = payoff - premium if position == "long" else premium - payoff

    fig, ax = plt.subplots(figsize=(8, 5))
    ax.plot(spot_range, profit, color=NAVY, linewidth=2)
    ax.axhline(0, color=WHITE, linewidth=1, linestyle="--", alpha=0.5)
    ax.fill_between(spot_range, profit, 0, where=(profit >= 0), color=GREEN, alpha=0.15)
    ax.fill_between(spot_range, profit, 0, where=(profit < 0), color=RED, alpha=0.15)
    ax.set_xlabel("Stock Price at Expiration")
    ax.set_ylabel("Profit / Loss")
    ax.set_title(f"{position.title()} {option_type.title()} Payoff Diagram")
    apply_white_transparent_style(fig)
    return _save(fig, filename)


def plot_debt_payoff_comparison(avalanche_months: int, snowball_months: int,
                                 avalanche_interest: float, snowball_interest: float,
                                 filename: str = "debt_payoff_comparison.png") -> str:
    fig, axes = plt.subplots(1, 2, figsize=(10, 5))
    axes[0].bar(0, avalanche_months, color=NAVY, width=0.6)
    add_gradient_bars(axes[0], [1], [snowball_months], width=0.6)
    for i, val in enumerate([avalanche_months, snowball_months]):
        axes[0].annotate(_smart_number(val), xy=(i, val), xytext=(0, 4), textcoords="offset points",
                          ha="center", va="bottom", color=WHITE, fontsize=9)
    axes[0].set_xticks([0, 1])
    axes[0].set_xticklabels(["Avalanche", "Snowball"])
    axes[0].set_title("Months to Debt-Free")
    axes[0].set_ylim(0, max(avalanche_months, snowball_months) * 1.15 or 1)

    axes[1].bar(0, avalanche_interest, color=NAVY, width=0.6)
    add_gradient_bars(axes[1], [1], [snowball_interest], width=0.6)
    for i, val in enumerate([avalanche_interest, snowball_interest]):
        axes[1].annotate(_abbreviate_money(val), xy=(i, val), xytext=(0, 4), textcoords="offset points",
                          ha="center", va="bottom", color=WHITE, fontsize=9)
    axes[1].set_xticks([0, 1])
    axes[1].set_xticklabels(["Avalanche", "Snowball"])
    axes[1].set_title("Total Interest Paid")
    axes[1].set_ylim(0, max(avalanche_interest, snowball_interest) * 1.15 or 1)

    fig.tight_layout()
    apply_white_transparent_style(fig, list(axes))
    format_currency_axis(axes[1], "y")
    if avalanche_months == snowball_months and avalanche_interest == snowball_interest:
        fig.text(0.5, 0.01, "With only one debt, Avalanche and Snowball are always identical -- "
                             "there's no choice of which debt to prioritize.",
                  ha="center", color=WHITE, fontsize=9, style="italic", alpha=0.8)
    return _save(fig, filename)


def plot_sequence_of_returns(forward_balances: list[float], reversed_balances: list[float],
                              filename: str = "sequence_of_returns.png") -> str:
    x = list(range(len(forward_balances)))
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.plot(x, forward_balances, label="Forward order (bad years first)", color=RED, linewidth=2)
    ax.plot(x, reversed_balances, label="Reversed order (bad years last)", color=NAVY, linewidth=2)
    ax.set_xlabel("Year")
    ax.set_ylabel("Portfolio Balance ($)")
    ax.set_title("Sequence-of-Returns Risk: Same Average Return, Different Order")
    ax.legend()
    apply_white_transparent_style(fig)
    return _save(fig, filename)
