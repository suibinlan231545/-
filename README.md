# 基于预训练模型的时尚图像服装检测与解析演示系统

> 《时尚智能：理论、技术及应用》课程项目 —— 用 Faster R-CNN 回答"衣服在哪里"，用 DeepLabV3 回答"哪些像素属于人"，再用肤色/发色过滤把人体收缩为衣着区域，最终输出一张"检测框 + 半透明掩码 + 轮廓"的融合结果图。

## 效果一览

六张不同风格时尚图像的融合结果（检测框 + 衣着掩码）：

![融合结果总览](results/gallery_fused.jpg)

单图四视图对比（原图 / 检测 / 分割 / 融合）：

![四宫格对比](results/01_street_suit_panel.jpg)

## 目录结构

```
.
├── detect_and_parse.py      # 主程序：检测 + 分割 + 融合可视化
├── make_gallery.py          # 把多张结果拼成一张总览图
├── make_figures.py          # 生成流程图与代码截图（论文/PPT 用）
├── build_paper.py           # 生成课程论文 Word
├── build_ppt.py             # 生成答辩 PPT
├── requirements.txt
├── examples/                # 6 张测试图片
├── results/                 # 运行输出（融合图 / 四宫格 / 掩码）
├── docs/                    # 流程图 fig_flow.png、代码截图 fig_code.png
├── 时尚智能-课程论文.docx
└── 时尚智能-答辩PPT.pptx
```

## 快速开始

```bash
# 1. 安装依赖（CPU 版即可，无需显卡）
pip install -r requirements.txt

# 2. 批量处理 examples/ 下所有图片
python detect_and_parse.py --input examples --output results

# 3. 生成总览图
python make_gallery.py --results results --out results/gallery_fused.jpg --cols 3

# 4. 处理单张图片
python detect_and_parse.py --input examples/01_street_suit.jpg --output results
```

首次运行会自动下载预训练权重（Faster R-CNN 约 160 MB，DeepLabV3 约 230 MB），之后走本地缓存。

### 命令行参数

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `--input` | `examples` | 单张图片路径，或图片目录 |
| `--output` | `results` | 结果输出目录 |
| `--score-thresh` | `0.5` | 检测置信度阈值，调低可检出更多候选 |
| `--device` | `auto` | `auto` / `cpu` / `cuda`，有显卡时自动切换 |
| `--no-panel` | 关闭 | 不输出 2×2 四宫格对比图 |

### 输出文件

每张输入图片会产生三个文件：

- `{name}_fused.jpg` —— 融合结果：检测框 + 橙色半透明衣着掩码 + 轮廓 + 类别图例
- `{name}_panel.jpg` —— 2×2 对比图：(a) 原图 (b) 检测 (c) 语义分割 (d) 融合
- `{name}_mask.png` —— 二值衣着掩码（白色为衣着区域）

终端会打印每张图的检测类别与置信度、衣着像素占 person 区域的比例、单图耗时。

## 技术方案

**检测支路**：`torchvision.models.detection.fasterrcnn_resnet50_fpn`（COCO 预训练）。主干 ResNet-50 + FPN 输出多尺度特征，RPN 生成候选框，RoI 特征经检测头完成分类与回归。代码只保留与穿着/配饰相关的类别：`person`、`backpack`、`handbag`、`tie`、`suitcase`、`umbrella`。

**解析支路**：`torchvision.models.segmentation.deeplabv3_resnet50`（VOC 预训练，21 通道输出）。按 ImageNet 均值方差标准化后前向，通道维 `argmax` 得到逐像素类别图，索引 15 为 `person`。

**服装区域后处理**：VOC 模型的 `person` 覆盖整具身体（含皮肤、头发），直接当服装掩码会连脸和腿一起涂色。因此在 HSV 空间取

- 肤色：色相 0～25 或 160～179、饱和度 40～180、明度 ≥ 90
- 深色发丝：明度 ≤ 60、饱和度 ≤ 120

合并后开运算去噪、膨胀 2 像素保护，再从 `person` 掩码中减去，得到衣着区域。

**可视化**：`rectangle` 画框（按类别配色）+ `addWeighted` 以 0.45 权重叠加橙色掩码 + `findContours` 描边 + 左下角类别统计图例，线宽与字号随图像尺寸自适应。

## 实验环境与结果

| 项目 | 配置 |
| --- | --- |
| 系统 | Windows 11（UEFI + GPT） |
| CPU | AMD Ryzen 9 7940HX（16 核 32 线程） |
| 内存 | 16 GB |
| Python | 3.13 |
| 框架 | PyTorch 2.15.0+cpu / torchvision 0.29.2+cpu |

六张测试图实测（纯 CPU）：

| 测试图 | 分辨率 | 检测结果（置信度） | 衣着占比 | 耗时/s |
| --- | --- | --- | --- | --- |
| 01_street_suit | 480×720 | person(0.999) | 0.283 | 2.54 |
| 02_street_jumpsuit | 667×1000 | person(0.998) | 0.557 | 3.53 |
| 03_runway_gown | 1152×2048 | person(0.992) | 0.217 | 11.34 |
| 04_indoor_dress | 320×320 | person(0.979)、handbag(0.979) | 0.027 | 1.24 |
| 05_street_jersey | 1072×1544 | person(0.999)、handbag(0.959, 0.560) | 0.391 | 6.96 |
| 06_studio_suit | 320×425 | person(0.999)、handbag(0.976) | 0.330 | 1.55 |

平均单图耗时 4.5 s，耗时与分辨率近似成正比。

## 已知局限

1. **语义粒度不足**：VOC 只有 20 类，只能区分"人 / 背景"，无法输出上衣、裤子、裙、鞋等细分类别，与真正的服装解析仍有差距。
2. **肤色过滤会误伤**：香槟金、米色等接近肤色区间的服装高光会被误删，导致掩码碎片化（03 号礼服、04 号长裙较明显）。
3. **边界粗糙**：DeepLabV3 输出步长为 8，边缘存在 1～3 像素抖动。
4. **多人遮挡**：VOC 模型对相互遮挡的人物容易产生粘连掩码，因此未纳入多人测试图。

## 改进方向

- 换用 LIP / ATR / CIHP 数据集训练的解析模型（SCHP、Graphonomy），直接输出 20 类以上服饰标签；
- 用 Mask R-CNN 替代检测模型，每个目标自带独立掩码，天然处理多人场景；
- 用颜色聚类或 GrabCut 替代固定 HSV 阈值，减少对米色/金属色服装的误伤；
- 串联"检测 → 解析 → 属性预测"，形成完整的时尚分析链路。

## 文档

- 课程论文：`时尚智能-课程论文.docx`（约 4100 字，含 5 幅图 3 张表、11 篇参考文献）
- 答辩 PPT：`时尚智能-答辩PPT.pptx`（12 页）

重新生成这两份文档：

```bash
python make_figures.py   # 流程图 + 代码截图
python build_paper.py    # 论文 Word
python build_ppt.py      # 答辩 PPT
```

## 小组分工

| 成员 | 主要工作 |
| --- | --- |
| （姓名 1） | 选题调研、论文撰写、参考文献整理 |
| （姓名 2） | 检测与分割代码实现、后处理算法调参 |
| （姓名 3） | 测试图收集、结果可视化、答辩 PPT 与仓库维护 |

## 说明

- 本仓库仅用于课程学习与演示，所有模型权重来自 torchvision 官方预训练模型，未做任何再训练。
- `examples/` 中的测试图片来自公开时尚摄影图片，仅作教学演示使用，版权归原作者所有。
