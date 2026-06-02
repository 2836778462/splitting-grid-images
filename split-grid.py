#!/usr/bin/env python3
"""
Grid image splitter - cross-platform version using Pillow
Automatically detects and splits grid layouts (comics, collages, contact sheets)
"""

import argparse
import sys
from pathlib import Path

# Check dependencies
try:
    from PIL import Image
except ImportError:
    print("Error: Pillow is not installed.", file=sys.stderr)
    print("\nTo install required dependencies, run:", file=sys.stderr)
    print("  pip install Pillow numpy", file=sys.stderr)
    print("\nOr use pip3 on some systems:", file=sys.stderr)
    print("  pip3 install Pillow numpy", file=sys.stderr)
    sys.exit(1)

try:
    import numpy as np
except ImportError:
    print("Error: NumPy is not installed.", file=sys.stderr)
    print("\nTo install required dependencies, run:", file=sys.stderr)
    print("  pip install Pillow numpy", file=sys.stderr)
    print("\nOr use pip3 on some systems:", file=sys.stderr)
    print("  pip3 install Pillow numpy", file=sys.stderr)
    sys.exit(1)


def compute_ranges(img_array, per_row=True):
    """Compute green-channel variance for each row or column"""
    if per_row:
        # For each row, compute max-min of green channel across all columns
        ranges = np.max(img_array[:, :, 1], axis=1) - np.min(img_array[:, :, 1], axis=1)
    else:
        # For each column, compute max-min of green channel across all rows
        ranges = np.max(img_array[:, :, 1], axis=0) - np.min(img_array[:, :, 1], axis=0)
    return ranges


def find_bands(arr, threshold, min_band):
    """Find consecutive background bands (gutters and margins)"""
    bands = []
    in_band = False
    start = 0

    for i in range(len(arr)):
        is_bg = arr[i] < threshold
        if is_bg and not in_band:
            start = i
            in_band = True
        elif not is_bg and in_band:
            end = i - 1
            if (end - start + 1) >= min_band:
                bands.append((start, end))
            in_band = False

    # Handle band at the end
    if in_band:
        end = len(arr) - 1
        if (end - start + 1) >= min_band:
            bands.append((start, end))

    return bands


def cells_from_bands(bands, max_val):
    """Compute cell regions from background bands"""
    cells = []
    prev_end = -1

    for start, end in bands:
        if start > prev_end + 1:
            cells.append((prev_end + 1, start - 1))
        prev_end = end

    # Cell after the last band
    if prev_end < max_val - 1:
        cells.append((prev_end + 1, max_val - 1))

    return cells


def split_grid(source, out_dir=None, prefix=None, threshold=25, min_band=4, min_cell=20):
    """Main function to split grid image"""
    source = Path(source)
    if not source.exists():
        raise FileNotFoundError(f"Source not found: {source}")

    # Set defaults
    if out_dir is None:
        out_dir = source.parent
    else:
        out_dir = Path(out_dir)

    out_dir.mkdir(parents=True, exist_ok=True)

    if prefix is None:
        prefix = source.stem

    # Load image
    print(f"Loading: {source}")
    img = Image.open(source)
    if img.mode != 'RGB':
        img = img.convert('RGB')

    img_array = np.array(img)
    height, width = img_array.shape[:2]

    # Compute ranges
    row_ranges = compute_ranges(img_array, per_row=True)
    col_ranges = compute_ranges(img_array, per_row=False)

    # Find bands
    row_bands = find_bands(row_ranges, threshold, min_band)
    col_bands = find_bands(col_ranges, threshold, min_band)

    # Get cells
    y_cells = cells_from_bands(row_bands, height)
    x_cells = cells_from_bands(col_bands, width)

    # Filter out sliver cells
    y_cells = [(s, e) for s, e in y_cells if (e - s + 1) >= min_cell]
    x_cells = [(s, e) for s, e in x_cells if (e - s + 1) >= min_cell]

    if not y_cells or not x_cells:
        raise ValueError(
            f"No cells detected. Try lowering -threshold (current: {threshold}) "
            f"or -min-band (current: {min_band}), or lowering -min-cell "
            f"(current: {min_cell}) if cells are very small."
        )

    num_rows = len(y_cells)
    num_cols = len(x_cells)
    total_panels = num_rows * num_cols

    print(f"Image:    {width}x{height}")
    print(f"Detected: {num_rows} rows x {num_cols} cols  ({total_panels} panels)")

    # Extract and save panels
    panel_idx = 0
    for r in range(num_rows):
        for c in range(num_cols):
            panel_idx += 1
            y_start, y_end = y_cells[r]
            x_start, x_end = x_cells[c]

            # Crop panel
            panel = img.crop((x_start, y_start, x_end + 1, y_end + 1))

            # Save
            out_name = f"{prefix}_panel{panel_idx}.png"
            out_path = out_dir / out_name
            panel.save(out_path, 'PNG')

            panel_w = x_end - x_start + 1
            panel_h = y_end - y_start + 1
            print(f"  -> {out_name}  ({panel_w}x{panel_h})  @({x_start},{y_start})")

    print(f"\nDone! {total_panels} panels saved to {out_dir}")


def main():
    parser = argparse.ArgumentParser(
        description='Split grid images into individual panels',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python split-grid.py comic.jpg
  python split-grid.py collage.png -t 40 -o ./output
  python split-grid.py sheet.png --threshold 30 --min-band 8
        """
    )

    parser.add_argument('source', help='Input image file (PNG/JPG/BMP)')
    parser.add_argument('-o', '--out-dir', help='Output directory (default: same as source)')
    parser.add_argument('-p', '--prefix', help='Output filename prefix (default: source basename)')
    parser.add_argument('-t', '--threshold', type=int, default=25,
                        help='Max variance for background detection (default: 25)')
    parser.add_argument('-b', '--min-band', type=int, default=4,
                        help='Minimum gutter width in pixels (default: 4)')
    parser.add_argument('-c', '--min-cell', type=int, default=20,
                        help='Minimum cell size in pixels (default: 20)')

    args = parser.parse_args()

    try:
        split_grid(
            source=args.source,
            out_dir=args.out_dir,
            prefix=args.prefix,
            threshold=args.threshold,
            min_band=args.min_band,
            min_cell=args.min_cell
        )
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
