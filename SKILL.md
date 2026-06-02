---
name: splitting-grid-images
description: Use when an image is a grid of panels (comic strips, photo collages, sticker sheets, contact sheets) with light/uniform gutters between cells, and the user wants each cell extracted as a separate file. Cross-platform — Python version (requires Pillow) works on all platforms; PowerShell version (Windows-only) needs no dependencies.
---

# Splitting Grid Images

Auto-detects the rows and columns of a panel grid by scanning for low-variance horizontal/vertical bands (the gutters and outer margins), then crops each cell to its own PNG. Works for any N×M layout — 1×N strips, 2×2 four-panel comics, 3×3 collages, contact sheets, etc.

**Two implementations available:**
- **Python version** (`split-grid.py`) — cross-platform, requires Pillow
- **PowerShell version** (`split-grid.ps1`) — Windows-only, no dependencies

## When to Use

- Comic strips and multi-panel comics (1×N, N×1, 2×2, 3×3, …)
- Photo collages, sticker sheets, contact sheets
- Any image with reasonably uniform light-colored gutters between cells

**Don't use when:**
- Cells touch with no visible gutter (no separator → can't detect)
- Cells are on an irregular layout (not a uniform grid)
- "Gutter" color is as varied as cell content (e.g. dark photo on dark background)

## Quick Reference

### Python (all platforms)
```bash
python3 ~/.claude/skills/splitting-grid-images/split-grid.py "<path-to-image>"
```

### PowerShell (Windows)
```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File "$env:USERPROFILE\.claude\skills\splitting-grid-images\split-grid.ps1" -Source "<path-to-image>"
```

Both output `<basename>_panel1.png` … `<basename>_panelN.png` next to the source. Numbering is left-to-right, top-to-bottom.

The scripts print the detected `rows × cols` so you can sanity-check before trusting the output.

## Parameters

### Python version
| Param | Short | Default | Purpose |
|---|---|---|---|
| `source` | (positional) | required | Input image (PNG/JPG/BMP) |
| `--out-dir` | `-o` | source's dir | Output directory |
| `--prefix` | `-p` | source basename | Output filename prefix |
| `--threshold` | `-t` | 25 | Max variance for background detection. Raise if gutters are slightly textured; lower if very pale. |
| `--min-band` | `-b` | 4 | Minimum gutter width in pixels. Raise to ignore thin uniform stripes inside cells (e.g. 1px borders, sky bands). |
| `--min-cell` | `-c` | 20 | Minimum cell size in pixels. Cells smaller than this are dropped — protects against edge noise. Lower if panels are intentionally tiny. |

### PowerShell version
| Param | Default | Purpose |
|---|---|---|
| `-Source` | required | Input image (PNG/JPG/BMP) |
| `-OutDir` | source's dir | Output directory |
| `-Prefix` | source basename | Output filename prefix |
| `-Threshold` | 25 | Max green-channel `max-min` for a row/col to count as "background". Raise if gutters are slightly textured; lower if the gutter is very pale. |
| `-MinBand` | 4 | Minimum consecutive background pixels to count as a gutter or outer margin. Raise to ignore thin uniform stripes inside cells (e.g. 1px borders, sky bands). |
| `-MinCell` | 20 | Minimum cell width/height in pixels. Cells smaller than this are dropped — protects against 1-2 px slivers at image edges that aren't truly cells. Lower if your panels are intentionally tiny. |

## How It Works

1. Loads the image into memory (Python: Pillow/NumPy; PowerShell: .NET Bitmap.LockBits)
2. For each row and each column, computes the green-channel variance (max - min)
3. Treats consecutive rows/cols with low variance (< Threshold, length ≥ MinBand) as background bands — these are the outer margins plus the gutters
4. Cells are the regions *between* bands (and the image edges)
5. Reports detected `rows × cols`, then crops and saves each cell

Both implementations use the same algorithm for consistent results.

## Common Issues

| Symptom | Likely cause | Fix |
|---|---|---|
| 1 panel detected (whole image) | Gutters too dark/textured | Raise `-Threshold` (e.g. 40–60) |
| Too few panels | A gutter wasn't detected | Raise `-Threshold`, or check that cells actually have a gutter |
| Too many panels — cells got over-split | A uniform stripe inside a cell (sky, table, paper) was treated as a gutter | Raise `-MinBand` (e.g. 10–20) |
| Crop includes black panel borders | Expected — the script cuts at the gutter, so the cell's own border is included | Trim afterward if you need pure content |
| Off by a couple of pixels | Source has anti-aliased gutter edges | Acceptable for most uses; tweak `-Threshold` slightly |

## Verifying Output

After running the script, always **read at least one output panel** to confirm the split looks correct. Wrong threshold values give plausible-looking row/col counts but misaligned crops.
