"""
Transparent table rendering: for any metric that produces pure numbers
rather than a natural chart shape. Clean, white-bordered, transparent
background -- and a color-coded (green-red) variant for the same data.
"""
import os
import matplotlib.pyplot as plt

from visuals.style import WHITE
from visuals.colorcoding import GREEN, YELLOW, RED, value_to_color

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "visualizations")


def _save(fig, filename: str) -> str:
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    path = os.path.join(OUTPUT_DIR, filename)
    fig.savefig(path, dpi=150, bbox_inches="tight", transparent=True)
    plt.close(fig)
    return path


def transparent_table(headers: list[str], rows: list[list], title: str = "",
                       color_mode: str = "default", cell_colors: list[list] = None,
                       filename: str = "table.png") -> str:
    """
    headers: column headers
    rows: list of row data (each a list matching headers)
    cell_colors: optional, same shape as rows, list of hex colors per cell
                 (used for redgreen mode -- if not provided in redgreen mode,
                 cells render white/transparent same as default)
    """
    n_rows, n_cols = len(rows), len(headers)
    fig, ax = plt.subplots(figsize=(1.6 * n_cols + 1, 0.5 * n_rows + 1.2))
    ax.axis("off")

    table = ax.table(cellText=rows, colLabels=headers, loc="center", cellLoc="center")
    table.auto_set_font_size(False)
    table.set_fontsize(10)
    table.scale(1, 1.8)

    for (row, col), cell in table.get_celld().items():
        cell.set_edgecolor(WHITE)
        cell.set_linewidth(1.2)
        cell.set_facecolor((0, 0, 0, 0))  # transparent
        cell.get_text().set_color(WHITE)
        if row == 0:
            cell.get_text().set_fontweight("bold")
        elif color_mode == "redgreen" and cell_colors is not None:
            color = cell_colors[row - 1][col]
            if color:
                cell.set_facecolor(color)
                cell.set_alpha(0.55)

    if title:
        ax.set_title(title, color=WHITE, fontsize=12, pad=14)
    fig.patch.set_alpha(0.0)
    return _save(fig, filename)


def head_to_head_table(entity_a_name: str, entity_b_name: str, metrics: dict,
                        title: str = "Head-to-Head Comparison", color_mode: str = "default",
                        filename: str = "head_to_head.png") -> str:
    """metrics: dict of {metric_name: (value_a, value_b)}"""
    headers = ["Metric", entity_a_name, entity_b_name]
    rows = [[name, f"{a:,.2f}" if isinstance(a, (int, float)) else a,
              f"{b:,.2f}" if isinstance(b, (int, float)) else b] for name, (a, b) in metrics.items()]

    cell_colors = None
    if color_mode == "redgreen":
        cell_colors = []
        for name, (a, b) in metrics.items():
            if isinstance(a, (int, float)) and isinstance(b, (int, float)):
                better_a = a >= b
                cell_colors.append([None, GREEN if better_a else RED, GREEN if not better_a else RED])
            else:
                cell_colors.append([None, None, None])

    return transparent_table(headers, rows, title, color_mode, cell_colors, filename)


def color_coded_metric_table(metrics: dict, thresholds: dict, title: str = "Financial Health",
                              filename: str = "color_coded_table.png") -> str:
    """
    metrics: {metric_name: value}
    thresholds: {metric_name: (green_cutoff, yellow_cutoff, higher_is_better)}
                value <= green_cutoff -> green, <= yellow_cutoff -> yellow, else red
                (flipped automatically if higher_is_better=False)
    """
    headers = ["Metric", "Value", "Status"]
    rows, cell_colors = [], []
    for name, value in metrics.items():
        green_cut, yellow_cut, higher_is_better = thresholds.get(name, (None, None, True))
        if green_cut is None:
            color, status = None, "N/A"
        else:
            check_value = value if higher_is_better else -value
            g, y = (green_cut, yellow_cut) if higher_is_better else (-green_cut, -yellow_cut)
            if check_value >= g:
                color, status = GREEN, "Healthy"
            elif check_value >= y:
                color, status = YELLOW, "Watch"
            else:
                color, status = RED, "Needs Attention"
        rows.append([name, f"{value:,.4f}" if isinstance(value, float) else value, status])
        cell_colors.append([None, color, color])

    return transparent_table(headers, rows, title, "redgreen", cell_colors, filename)


if __name__ == "__main__":
    path = color_coded_metric_table(
        metrics={"DTI Ratio": 0.30, "Emergency Fund (months)": 4.0, "Savings Rate": 0.15},
        thresholds={
            "DTI Ratio": (0.36, 0.43, False),
            "Emergency Fund (months)": (6, 3, True),
            "Savings Rate": (0.20, 0.10, True),
        },
    )
    print("Saved:", path)
