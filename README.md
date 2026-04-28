

# Splitting Grid Images

A Windows-only PowerShell tool for extracting individual panels from grid-based images such as comic strips, photo collages, sticker sheets, and contact sheets.

## When to Use

This tool is ideal when you have an image that consists of multiple panels arranged in a grid format with light or uniform gutters between cells, and you need to extract each cell as a separate image file.

## Quick Reference

```powershell
.\split-grid.ps1 -ImagePath "path\to\image.png" -Columns 3 -Rows 2
```

## Parameters

| Parameter | Description | Required |
|-----------|-------------|----------|
| `-ImagePath` | Path to the source image file | Yes |
| `-Columns` | Number of columns in the grid | Yes |
| `-Rows` | Number of rows in the grid | Yes |
| `-OutputDir` | Output directory (default: current directory) | No |
| `-GutterSize` | Size of gutter between cells in pixels (default: auto-detect) | No |

## How It Works

1. The script uses .NET System.Drawing to load the source image
2. It calculates cell dimensions based on grid parameters and gutter size
3. Each cell is cropped and saved as a separate image file
4. Output files are named with row and column indices (e.g., `image_01x01.png`)

## Common Issues

- **Blank images**: Ensure gutter size is correct
- **Misaligned crops**: Verify column and row counts match the actual grid
- **Large images**: The script processes images in memory; very large images may cause memory issues

## Verifying Output

After running the script, verify that:
- All expected panel files were created
- Each panel contains exactly one cell content
- No partial cells or cut-off content

## Requirements

- Windows OS
- PowerShell 5.0 or later
- .NET Framework (included with Windows)

No Python installation required.