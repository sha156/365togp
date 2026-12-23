"""Compare standard and TAB staff edges in one light-page editor screenshot."""

import argparse
from statistics import median

from PIL import Image


def staff_edges(image, page, band, lines):
    """Measure long staff lines inside an operator-selected vertical range."""
    left, right = page
    top, bottom = band
    if not (0 <= left < right <= image.width and 0 <= top < bottom <= image.height):
        raise ValueError(f"Invalid page bounds {page} or staff range {band}")
    width = right - left
    ink = image.crop((left, top, right, bottom)).convert("L").point(lambda v: 255 if v < 215 else 0)
    rows = []
    for y in range(ink.height):
        row = ink.crop((0, y, width, y + 1))
        box = row.getbbox()
        if not box:
            continue
        span = box[2] - box[0]
        if span >= width * 0.4 and row.histogram()[255] >= span * 0.7:
            rows.append((y, left + box[0], left + box[2] - 1))
    # Merge adjacent antialiased rows into a single staff line.
    groups = []
    for row in rows:
        if not groups or row[0] > groups[-1][-1][0] + 1:
            groups.append([])
        groups[-1].append(row)
    if len(groups) != lines:
        raise ValueError(f"Expected {lines} lines in {band}, detected {len(groups)}. Inspect the image and bounds.")
    edges = tuple(median(median(r[i] for r in group) for group in groups) for i in (1, 2))
    if edges[0] == left or edges[1] == right - 1:
        raise ValueError(f"Staff in {band} touches the crop boundary. Include both margins.")
    return edges


def check_width(image, page, bands, tolerance=3):
    if len(bands) != 4 or any(a[1] > b[0] for a, b in zip(bands, bands[1:])):
        raise ValueError("Supply four separate staff ranges from top to bottom")
    edges = [staff_edges(image, page, band, lines) for band, lines in zip(bands, (5, 6, 5, 6))]
    if any(max(axis) - min(axis) > tolerance for axis in zip(*edges)):
        raise ValueError(f"Staff edges differ by more than {tolerance} px. Reference and final pairs: {edges}")
    return edges


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image")
    parser.add_argument("--page", required=True, type=int, nargs=2, metavar=("LEFT", "RIGHT"))
    parser.add_argument("--staff", required=True, type=int, nargs=2, action="append", metavar=("TOP", "BOTTOM"),
                        help="Repeat for reference standard, reference TAB, final standard and final TAB")
    args = parser.parse_args()
    try:
        with Image.open(args.image) as im:
            print("Reference and final staff edges in pixels", check_width(im, args.page, args.staff))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
