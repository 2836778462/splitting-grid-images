param(
    [Parameter(Mandatory=$true)][string]$Source,
    [string]$OutDir,
    [int]$Threshold = 25,
    [int]$MinBand = 4,
    [int]$MinCell = 20,
    [string]$Prefix
)

$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

if (-not (Test-Path $Source)) { throw "Source not found: $Source" }
$Source = (Resolve-Path $Source).Path

if (-not $OutDir) { $OutDir = Split-Path $Source -Parent }
if (-not (Test-Path $OutDir)) { New-Item -ItemType Directory -Path $OutDir | Out-Null }

if (-not $Prefix) {
    $Prefix = [System.IO.Path]::GetFileNameWithoutExtension($Source)
}

Add-Type -ReferencedAssemblies System.Drawing -TypeDefinition @"
using System;
using System.Drawing;
using System.Drawing.Imaging;
using System.Runtime.InteropServices;

public static class GridSplitter {
    public static int[] Ranges(string path, bool perRow) {
        using (Bitmap b = new Bitmap(path)) {
            Rectangle rect = new Rectangle(0, 0, b.Width, b.Height);
            BitmapData d = b.LockBits(rect, ImageLockMode.ReadOnly, PixelFormat.Format24bppRgb);
            int stride = d.Stride;
            int w = b.Width, h = b.Height;
            byte[] bytes = new byte[stride * h];
            Marshal.Copy(d.Scan0, bytes, 0, bytes.Length);
            b.UnlockBits(d);

            int len = perRow ? h : w;
            int[] ranges = new int[len];
            for (int i = 0; i < len; i++) {
                int minV = 255, maxV = 0;
                if (perRow) {
                    int rs = i * stride;
                    for (int x = 0; x < w; x++) {
                        int g = bytes[rs + x*3 + 1];
                        if (g < minV) minV = g;
                        if (g > maxV) maxV = g;
                    }
                } else {
                    for (int y = 0; y < h; y++) {
                        int g = bytes[y * stride + i*3 + 1];
                        if (g < minV) minV = g;
                        if (g > maxV) maxV = g;
                    }
                }
                ranges[i] = maxV - minV;
            }
            return ranges;
        }
    }

    public static int[] Size(string path) {
        using (Bitmap b = new Bitmap(path)) {
            return new int[] { b.Width, b.Height };
        }
    }

    public static void CropSave(string srcPath, string dstPath, int x, int y, int w, int h) {
        using (Bitmap src = new Bitmap(srcPath)) {
            using (Bitmap dst = new Bitmap(w, h)) {
                using (Graphics g = Graphics.FromImage(dst)) {
                    g.DrawImage(src, new Rectangle(0, 0, w, h),
                                new Rectangle(x, y, w, h), GraphicsUnit.Pixel);
                }
                dst.Save(dstPath, ImageFormat.Png);
            }
        }
    }
}
"@

$size = [GridSplitter]::Size($Source)
$W = $size[0]
$H = $size[1]

$rowR = [GridSplitter]::Ranges($Source, $true)
$colR = [GridSplitter]::Ranges($Source, $false)

function FindBands {
    param([int[]]$arr, [int]$thr, [int]$minBand)
    $bands = New-Object System.Collections.Generic.List[object]
    $inBand = $false
    $start = 0
    for ($i = 0; $i -lt $arr.Length; $i++) {
        $isBg = $arr[$i] -lt $thr
        if ($isBg -and -not $inBand) { $start = $i; $inBand = $true }
        elseif (-not $isBg -and $inBand) {
            $end = $i - 1
            if (($end - $start + 1) -ge $minBand) {
                $bands.Add([pscustomobject]@{ Start = $start; End = $end })
            }
            $inBand = $false
        }
    }
    if ($inBand) {
        $end = $arr.Length - 1
        if (($end - $start + 1) -ge $minBand) {
            $bands.Add([pscustomobject]@{ Start = $start; End = $end })
        }
    }
    return $bands
}

function CellsFromBands {
    param($bands, [int]$max)
    $cells = New-Object System.Collections.Generic.List[object]
    $prevEnd = -1
    foreach ($b in $bands) {
        if ($b.Start -gt $prevEnd + 1) {
            $cells.Add([pscustomobject]@{ Start = $prevEnd + 1; End = $b.Start - 1 })
        }
        $prevEnd = $b.End
    }
    if ($prevEnd -lt $max - 1) {
        $cells.Add([pscustomobject]@{ Start = $prevEnd + 1; End = $max - 1 })
    }
    return $cells
}

$rowBands = FindBands -arr $rowR -thr $Threshold -minBand $MinBand
$colBands = FindBands -arr $colR -thr $Threshold -minBand $MinBand

$yCells = CellsFromBands -bands $rowBands -max $H
$xCells = CellsFromBands -bands $colBands -max $W

# Drop sliver cells (edge noise like a 1-2 px non-background row at the image boundary)
$yCells = @($yCells | Where-Object { ($_.End - $_.Start + 1) -ge $MinCell })
$xCells = @($xCells | Where-Object { ($_.End - $_.Start + 1) -ge $MinCell })

if ($yCells.Count -lt 1 -or $xCells.Count -lt 1) {
    throw "No cells detected. Try lowering -Threshold or -MinBand, or lowering -MinCell if cells are very small."
}

Write-Host ("Image:    {0}x{1}" -f $W, $H)
Write-Host ("Detected: {0} rows x {1} cols  ({2} panels)" -f $yCells.Count, $xCells.Count, ($yCells.Count * $xCells.Count))

$panelIdx = 0
for ($r = 0; $r -lt $yCells.Count; $r++) {
    for ($c = 0; $c -lt $xCells.Count; $c++) {
        $panelIdx++
        $yc = $yCells[$r]
        $xc = $xCells[$c]
        $w = [int]($xc.End - $xc.Start + 1)
        $h = [int]($yc.End - $yc.Start + 1)
        $name = "{0}_panel{1}.png" -f $Prefix, $panelIdx
        $out = Join-Path $OutDir $name
        [GridSplitter]::CropSave($Source, $out, [int]$xc.Start, [int]$yc.Start, $w, $h)
        Write-Host ("  -> {0}  ({1}x{2})  @({3},{4})" -f $name, $w, $h, $xc.Start, $yc.Start)
    }
}
