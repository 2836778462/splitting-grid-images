# Splitting Grid Images

自动检测并分割网格图像（漫画、拼贴画、联系表等）为单独的面板文件。

## 快速开始

### Python 版本（跨平台）

**安装依赖：**
```bash
pip install Pillow numpy
```

**使用：**

```bash
python split-grid.py your-image.jpg
```

### PowerShell 版本（仅 Windows）

无需安装依赖，直接运行：
```powershell
.\split-grid.ps1 -Source your-image.jpg
```

## 功能特性

- ✅ 自动检测网格行列数（无需手动指定）
- ✅ 支持任意 N×M 布局（1×N 条漫、2×2、3×3 等）
- ✅ 处理各种格式（PNG/JPG/BMP）
- ✅ 可调参数适应不同图像
- ✅ 跨平台支持（Python）+ Windows 原生支持（PowerShell）

## 适用场景

- 漫画条和多格漫画
- 照片拼贴画
- 贴纸表
- 联系表（contact sheets）
- 任何有均匀浅色分隔线的网格图像

## 使用示例

### Python 版本

```bash
# 基础用法
python split-grid.py comic.jpg

# 指定输出目录
python split-grid.py collage.png -o ./output

# 调整参数（适应深色分隔线）
python split-grid.py sheet.png -t 40 -b 8

# 查看帮助
python split-grid.py --help
```

### PowerShell 版本

```powershell
# 基础用法
.\split-grid.ps1 -Source comic.jpg

# 指定输出目录
.\split-grid.ps1 -Source collage.png -OutDir .\output

# 调整参数
.\split-grid.ps1 -Source sheet.png -Threshold 40 -MinBand 8
```

## 参数说明

| 参数 | 默认值 | 说明 |
|---|---|---|
| `threshold` / `-Threshold` | 25 | 背景检测阈值。分隔线有纹理时提高；很浅时降低 |
| `min-band` / `-MinBand` | 4 | 最小分隔线宽度（像素）。提高可忽略单元格内的细线 |
| `min-cell` / `-MinCell` | 20 | 最小单元格尺寸（像素）。过滤掉边缘噪声 |

## 输出

生成文件：`<basename>_panel1.png` ... `<basename>_panelN.png`

编号顺序：从左到右、从上到下

脚本会打印检测到的 `rows × cols` 供验证。

## 常见问题

| 症状 | 可能原因 | 解决方案 |
|---|---|---|
| 只检测到 1 个面板 | 分隔线太暗/有纹理 | 提高 `threshold` 到 40-60 |
| 面板太少 | 某些分隔线未被检测到 | 提高 `threshold` |
| 面板太多（过度分割） | 单元格内的均匀条纹被当作分隔线 | 提高 `min-band` 到 10-20 |

## 工作原理

1. 加载图像到内存
2. 计算每行每列的绿色通道方差（max - min）
3. 低方差的连续区域识别为背景带（分隔线和边距）
4. 单元格是背景带之间的区域
5. 裁剪并保存每个单元格

两个实现使用相同算法，结果一致。

## 技术细节

- **Python 版本**：使用 Pillow + NumPy，跨平台
- **PowerShell 版本**：使用 .NET System.Drawing，仅 Windows，无额外依赖

