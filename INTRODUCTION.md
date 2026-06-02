# Splitting Grid Images - Skill 介绍

## 📋 功能简介

这是一个**智能网格图像分割工具**，能够自动检测并分割包含多个面板的网格图像。无需手动指定行列数，系统会通过分析图像中的分隔线（gutters）自动识别网格结构，然后将每个单元格导出为独立的 PNG 文件。

### 核心功能

- 🔍 **自动检测网格布局** - 无需手动输入行列数，智能识别 N×M 任意布局
- ✂️ **精准分割** - 基于绿色通道方差分析，准确定位分隔线位置
- 🎯 **灵活参数调节** - 提供阈值、最小带宽、最小单元格等参数微调
- 🌐 **跨平台支持** - Python 版本支持所有操作系统，Windows 还有原生 PowerShell 版本
- 📦 **批量输出** - 自动命名（panel1, panel2...），按从左到右、从上到下顺序编号

## 💡 适用场景

### 推荐使用

- **漫画处理**：条漫（1×N）、四格漫画（2×2）、九宫格漫画（3×3）
- **照片拼贴**：Instagram 九宫格、照片墙、拼贴画作品
- **贴纸表/素材表**：游戏素材、表情包合集、设计素材集
- **联系表（Contact Sheets）**：摄影作品预览、缩略图集合
- **任何有均匀浅色分隔线的网格图像**

### 不适用场景

- ❌ 单元格之间**无明显分隔线**（紧密相连）
- ❌ **不规则布局**（非统一网格，如错位拼接）
- ❌ 分隔线颜色**与内容方差相近**（如深色照片配深色背景）
- ❌ 需要识别**图像内容**进行智能分割（本工具基于几何特征，非 AI 识别）

## 🚀 使用方法

### Python 版本（推荐，跨平台）

**第一步：安装依赖**
```bash
pip install Pillow numpy
# 或在某些系统上使用
pip3 install Pillow numpy
```

**第二步：基础使用**
```bash
# 最简单用法
python split-grid.py comic.jpg

# 指定输出目录
python split-grid.py photo-grid.png -o ./output

# 调整参数（深色/有纹理的分隔线）
python split-grid.py collage.jpg --threshold 40

# 查看所有参数
python split-grid.py --help
```

**参数说明**
```bash
python split-grid.py <图像文件> [选项]

选项：
  -o, --out-dir     输出目录（默认：与源图同目录）
  -p, --prefix      输出文件名前缀（默认：源文件名）
  -t, --threshold   背景检测阈值（默认：25）
  -b, --min-band    最小分隔线宽度（默认：4 像素）
  -c, --min-cell    最小单元格尺寸（默认：20 像素）
```

### PowerShell 版本（Windows 专属，无需依赖）

```powershell
# 基础使用
.\split-grid.ps1 -Source comic.jpg

# 完整参数
.\split-grid.ps1 -Source photo.png -OutDir .\output -Threshold 40 -MinBand 8
```

## ⚙️ 参数调优指南

### 核心参数详解

| 参数 | 默认值 | 作用 | 何时调整 |
|---|---|---|---|
| **threshold** | 25 | 判断是否为背景的方差阈值 | 分隔线有纹理/不够白 → 提高到 40-60<br>分隔线很浅/接近白色 → 降低到 10-20 |
| **min-band** | 4px | 最小分隔线宽度 | 过度分割（单元格内的线被误判）→ 提高到 8-20<br>细分隔线未被检测 → 降低到 2-3 |
| **min-cell** | 20px | 最小单元格尺寸 | 边缘出现 1-2px 碎片 → 保持或提高<br>处理微型面板 → 降低到 10 以下 |

### 常见问题排查

| 问题现象 | 原因分析 | 解决方案 |
|---|---|---|
| 只检测到 1 个面板（整张图） | 分隔线太暗或有明显纹理 | 提高 `-t/--threshold` 到 40-60 |
| 面板数量少于预期 | 某些分隔线未被识别 | 提高阈值或检查分隔线是否存在 |
| 面板被过度分割 | 单元格内的均匀区域被当作分隔线<br>（如天空、桌面、纯色背景） | 提高 `-b/--min-band` 到 10-20 |
| 裁剪包含黑色边框 | 正常现象：脚本在分隔线处切割，<br>单元格自带的边框会被保留 | 如需纯内容，后期手动裁剪边框 |
| 位置偏移几个像素 | 分隔线有抗锯齿渐变边缘 | 可接受误差，或微调阈值 |

## ⚠️ 注意事项

### 使用前

1. **验证分隔线** - 确保网格有明显的浅色分隔线（白色、浅灰、浅色背景最佳）
2. **检查布局规整性** - 必须是规则的 N×M 网格，不支持错位或不规则排列
3. **准备输出空间** - 确保输出目录有足够磁盘空间

### 使用中

4. **查看检测结果** - 脚本会打印检测到的 `rows × cols`，先确认数量是否正确
5. **抽查输出** - 至少打开 1-2 个输出文件，确认裁剪位置准确无误
6. **参数迭代** - 如果结果不理想，根据上表调整参数后重新运行

### 技术限制

7. **Python 版本需要依赖** - 首次使用需安装 Pillow 和 NumPy
8. **PowerShell 版本仅 Windows** - macOS/Linux 用户请使用 Python 版本
9. **颜色通道依赖** - 算法基于绿色通道分析，极端色彩图像可能效果不佳
10. **内存占用** - 大尺寸图像（如 8K 以上）会占用较多内存

## 🏷️ 标签

```
#图像处理 #网格分割 #漫画工具 #批量裁剪 #自动化
#image-processing #grid-splitting #comic-tools #batch-cropping
#automation #python #powershell #cross-platform #pillow
#photo-collage #contact-sheet #sticker-sheet #panel-extraction
#computer-vision #image-analysis #command-line-tool #cli
```

## 📊 工作原理（技术说明）

### 算法流程

1. **像素加载** - 将图像加载到内存（Python: Pillow + NumPy；PowerShell: .NET Bitmap）
2. **方差计算** - 对每一行/列，计算绿色通道的 `max - min` 值
3. **背景带识别** - 方差低于阈值且宽度 ≥ MinBand 的连续区域标记为背景
4. **单元格定位** - 背景带之间的区域即为单元格
5. **过滤噪声** - 丢弃尺寸 < MinCell 的边缘碎片
6. **裁剪输出** - 按行列顺序导出每个单元格为 PNG

### 为什么选择绿色通道？

人眼对绿色最敏感，绿色通道包含最多亮度信息，能更可靠地区分内容区域和空白分隔区域。

### 两种实现对比

| 特性 | Python 版本 | PowerShell 版本 |
|---|---|---|
| 平台支持 | Windows/macOS/Linux | 仅 Windows |
| 依赖要求 | 需要 Pillow + NumPy | 无需额外依赖 |
| 性能 | NumPy 向量化，快速 | .NET LockBits，快速 |
| 算法一致性 | ✅ 完全相同 | ✅ 完全相同 |

## 📝 输出示例

```
输入：comic_strip.jpg (1200x400, 4 格横向漫画)

运行：python split-grid.py comic_strip.jpg

输出：
  Image:    1200x400
  Detected: 1 rows x 4 cols  (4 panels)
  -> comic_strip_panel1.png  (290x380)  @(10,10)
  -> comic_strip_panel2.png  (290x380)  @(310,10)
  -> comic_strip_panel3.png  (290x380)  @(610,10)
  -> comic_strip_panel4.png  (290x380)  @(910,10)
  
  Done! 4 panels saved to current directory
```

## 🎓 最佳实践

1. **先用默认参数** - 大多数情况默认值就能工作
2. **渐进式调整** - 每次只改一个参数，观察效果变化
3. **保留原图** - 脚本不会修改源文件，可以放心多次尝试
4. **批量处理** - 相似图像可以使用相同参数批量处理
5. **文档记录** - 如果调整了参数，记录下来供类似图像使用

---

**版本**：1.0  
**许可**：开源免费  
**支持**：提交 Issue 或 Pull Request
