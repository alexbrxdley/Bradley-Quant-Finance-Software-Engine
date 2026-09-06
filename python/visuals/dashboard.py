"""
Dashboard Composer: combines any set of previously-generated chart/table PNGs
(white-on-transparent) into a single composite dashboard image, laid out in
a grid, on a dark background matching the site theme.

Two use cases, same underlying function:
  1. All visualizations generated for ONE metric, combined into one dashboard.
  2. Hand-picked visualizations from MULTIPLE different metrics, combined
     into one custom cross-metric dashboard.
"""
import os
import math
import numpy as np
from PIL import Image

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "visualizations")
DASHBOARD_BG = (13, 18, 30, 255)  # kept for backwards compatibility; gradient is now the default

# Matches the site's exact CSS: linear-gradient(135deg, #1A1A1A 0%, #070707 73%)
GRADIENT_COLOR_1 = (26, 26, 26)
GRADIENT_COLOR_2 = (7, 7, 7)
GRADIENT_ANGLE_DEG = 135
GRADIENT_STOP = 0.73


def make_gradient_background(width: int, height: int, color1=GRADIENT_COLOR_1, color2=GRADIENT_COLOR_2,
                              angle_deg: float = GRADIENT_ANGLE_DEG, stop: float = GRADIENT_STOP) -> Image.Image:
    """
    Builds a real diagonal linear gradient (not a flat fill), matching the
    site's CSS: linear-gradient(135deg, #1A1A1A 0%, #070707 73%).
    """
    angle_rad = math.radians(angle_deg - 90)
    dx, dy = math.cos(angle_rad), math.sin(angle_rad)

    y, x = np.mgrid[0:height, 0:width]
    proj = x * dx + y * dy
    proj_min, proj_max = proj.min(), proj.max()
    proj_norm = (proj - proj_min) / (proj_max - proj_min) if proj_max > proj_min else proj * 0

    t = np.clip(proj_norm / stop, 0, 1)
    r = (color1[0] + (color2[0] - color1[0]) * t).astype(np.uint8)
    g = (color1[1] + (color2[1] - color1[1]) * t).astype(np.uint8)
    b = (color1[2] + (color2[2] - color1[2]) * t).astype(np.uint8)
    a = np.full_like(r, 255)

    arr = np.dstack([r, g, b, a])
    return Image.fromarray(arr, mode="RGBA")


def build_dashboard(image_paths: list[str], title: str = None, filename: str = "dashboard.png",
                     bg_color: tuple = None, columns: int = None) -> str:
    """
    image_paths: list of paths to previously-saved (transparent) chart/table PNGs.
    Combines them into a grid on a real diagonal gradient background (matching
    the site's dark theme) and saves the result. Pass bg_color for a flat
    fill instead of the gradient, if ever needed.
    """
    if not image_paths:
        raise ValueError("No images provided to build_dashboard().")

    images = [Image.open(p).convert("RGBA") for p in image_paths]
    n = len(images)
    columns = columns or min(3, n)
    rows = math.ceil(n / columns)

    cell_w = max(img.width for img in images)
    cell_h = max(img.height for img in images)
    padding = 30
    title_height = 80 if title else 0

    canvas_w = columns * cell_w + (columns + 1) * padding
    canvas_h = rows * cell_h + (rows + 1) * padding + title_height

    canvas = (Image.new("RGBA", (canvas_w, canvas_h), bg_color) if bg_color
              else make_gradient_background(canvas_w, canvas_h))

    if title:
        from PIL import ImageDraw, ImageFont
        draw = ImageDraw.Draw(canvas)
        try:
            font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 32)
        except Exception:
            font = ImageFont.load_default()
        bbox = draw.textbbox((0, 0), title, font=font)
        text_w = bbox[2] - bbox[0]
        draw.text(((canvas_w - text_w) / 2, 20), title, fill=(255, 255, 255, 255), font=font)

    for i, img in enumerate(images):
        row, col = divmod(i, columns)
        x = padding + col * (cell_w + padding)
        y = title_height + padding + row * (cell_h + padding)
        # center each image within its cell
        offset_x = x + (cell_w - img.width) // 2
        offset_y = y + (cell_h - img.height) // 2
        canvas.alpha_composite(img, (offset_x, offset_y))

    path = os.path.join(OUTPUT_DIR, filename)
    canvas.convert("RGB").save(path)
    return path


if __name__ == "__main__":
    import glob
    sample_images = sorted(glob.glob(os.path.join(OUTPUT_DIR, "*.png")))[:4]
    if sample_images:
        path = build_dashboard(sample_images, title="Sample Dashboard", filename="sample_dashboard.png")
        print("Saved:", path)
    else:
        print("No sample images found -- generate some charts first.")
