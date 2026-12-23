# 基于自训练 18 类检测器的时尚图像服装检测与解析系统

> 《时尚智能：理论、技术及应用》课程项目 —— 在 1158 张 Fashionpedia 图片、18 个服饰/配饰类别上自己训练 Faster R-CNN（MobileNetV3-Large + FPN），输出 18 类检测框；分割支路用 DeepLabV3 取 person 区域，再做头肩裁切与纹理感知肤色过滤得到衣着掩码，最终输出一张“18 类检测框 + 半透明掩码 + 轮廓”的融合结果图，并配有一个可直接操作的桌面可视化界面。

## 效果一览

可视化界面（选择图片 → 一键检测解析 → 切换视图）：

![可视化界面](docs/fig_ui.png)

六张不同风格时尚图像的融合结果（18 类检测框 + 衣着掩码）：

![融合结果总览](results/gallery_fused.jpg)

单图四视图对比（原图 / 18 类检测 / person 分割 / 融合）：

![四宫格对比](results/01_street_suit_panel.jpg)

## 目录结构

```
.
├── gui_app.py               # 可视化展示界面（tkinter 桌面 GUI）
├── 启动界面.bat             # Windows 双击启动界面（可选）
├── detect_and_parse.py      # 主程序：18 类检测 + 分割 + 融合可视化
├── fashion_model.py         # 18 类名称 / 中文名 / 配色 / 模型构建
├── train_detector.py        # 阶段一训练：冻结主干微调 10 轮
├── finetune_detector.py     # 阶段二训练：解冻主干、冻结 BN 微调 4 轮
├── make_gallery.py          # 把多张结果拼成一张总览图
├── make_figures.py          # 生成流程图与代码截图（论文用）
├── make_data_fig.py         # 生成数据准备流程图
├── make_six_row.py          # 生成六图横排对比图
├── make_ui_shot.py          # 生成界面截图（需要真实桌面会话）
├── build_paper.py           # 生成课程论文 Word
├── build_ppt.py             # 生成答辩 PPT
├── build_ppt_script.py      # 生成答辩 PPT 讲解稿 Word
├── requirements.txt
├── models/
│   └── fashion_detector_18class.pth   # 自训练 18 类检测器权重（约 72.9 MB）
├── examples/                # 6 张演示测试图片（不参与训练）
├── results/                 # 运行输出（融合图 / 四宫格 / 掩码 / 训练与推理记录）
├── data/
│   ├── dataset_manifest.csv
│   ├── annotation_guide.md
│   ├── fp1158/              # 主检测数据集：1158 张、18 类、4680 框
│   │   ├── images/          # fp_0001.jpg ～ fp_1158.jpg
│   │   ├── annotations_coco.json
│   │   ├── dataset_manifest.csv
│   │   ├── splits/          # train_ids.txt / val_ids.txt / test_ids.txt
│   │   └── README.md
│   └── fp300/               # 旧版 300 张 46 类扩展集（legacy，不参与本次训练）
├── docs/                    # 流程图、代码截图、仓库截图、界面截图、数据流程图
├── 时尚智能-课程论文.docx
├── 时尚智能-答辩PPT.pptx
└── 时尚智能-答辩PPT讲解稿.docx
```

## 快速开始

```bash
# 1. 安装依赖（无显卡也能跑；有 CUDA 时自动使用 GPU）
pip install -r requirements.txt

# 2. 启动可视化界面（推荐演示用）
python gui_app.py

# 3. 或者用命令行批量处理 examples/ 下所有图片（自动加载 models/ 下自训练权重）
python detect_and_parse.py --input examples --output results

# 4. 生成总览图
python make_gallery.py --results results --out results/gallery_fused.jpg --cols 3

# 5. 处理单张图片（指定 GPU 或 CPU）
python detect_and_parse.py --input examples/01_street_suit.jpg --output results --device cuda
```

检测权重已随仓库放在 `models/fashion_detector_18class.pth`，无需重新训练；首次运行只会自动下载 DeepLabV3 的 VOC 预训练权重（约 230 MB），之后走本地缓存。

## 自己训练模型

### 数据集：1158 张、18 类、4680 框

- 数据来自公开时尚标注数据集 **Fashionpedia 的验证集划分**，共 1158 张图片，采用 **CC BY 4.0** 许可，仅用于课程学习与演示。
- Fashionpedia 原始有 46 类服饰、配饰和服装细节标签；本项目将其归并为 18 个主要检测类别（1 张图可能同时有多个类别与多个框），剔除领口、袖口、口袋等 27～46 号细节类和 umbrella，最终保留 **4680 个有效检测框**。
- 固定随机种子 42，按 8:1:1 划分为 **926 张训练 / 116 张验证 / 116 张测试**。
- 另有 6 张公开渠道演示图，只做最终可视化测试，不参与训练，且与 1158 张图片哈希完全不重复；整个图片池为 **1164 张**。
- 标注继承公开数据，**没有手工重标**；6 张演示图逐张核对了可读性、场景与类别。

18 类顺序（模型内部为 1-based，0 为背景）：`top`、`jacket`、`coat`、`dress`、`jumpsuit`、`pants`、`shorts`、`skirt`、`shoe`、`socks_tights`、`bag`、`belt`、`hat`、`glasses`、`headwear`、`glove`、`watch`、`scarf`。各类标注框数：鞋 1566、上衣 634、连衣裙 508、裤子 314、袜子/打底裤 223、包 214、夹克 183、腰带 164、裙子 162、眼镜 130、大衣 109、头饰 109、短裤 106、手表 84、帽子 74、围巾 48、手套 31、连体裤 21。详细字段、许可与归并映射见 [`data/fp1158/README.md`](data/fp1158/README.md) 和 [`data/annotation_guide.md`](data/annotation_guide.md)。

### 两阶段微调

检测器使用 `torchvision.models.detection.fasterrcnn_mobilenet_v3_large_fpn` 结构，把原 91 类检测头替换为 18 类 + 背景共 19 类：

1. **加载初始化**：加载 COCO 预训练权重（只作为初始化，不是最终推理模型）；
2. **阶段一（10 轮）**：冻结主干，只训练 RPN 与检测头；SGD，lr=0.002，momentum=0.9，weight_decay=5e-4，余弦退火，batch=4，输入短边 640 / 长边 ≤960，开启 CUDA 混合精度；
3. **阶段二（4 轮）**：解冻 MobileNetV3 主干并冻结 BatchNorm 统计量，主干 lr=3e-5、检测头 lr=2e-4，继续微调 4 轮；
4. 保存验证集最优权重到 `models/fashion_detector_18class.pth`（best epoch 14，约 72.9 MB）。

复现训练命令（需要 GPU，建议 8 GB 显存以上）：

```bash
# 数据从 parquet 整理为 18 类 COCO（若 data/fp1158 已存在可跳过）
python _retrain/prepare_dataset.py

# 阶段一：冻结主干 10 轮，best 权重保存到 models/fashion_detector_18class.pth
python train_detector.py --epochs 10 --batch-size 4 --lr 0.002 --out models/fashion_detector_18class.pth

# 阶段二：从阶段一权重继续，解冻主干、冻结 BN 微调 4 轮
python finetune_detector.py --epochs 4 --batch-size 4 --lr-backbone 3e-5 --lr-head 2e-4 --ckpt models/fashion_detector_18class.pth
```

> 注：`_retrain/` 是本地数据整理与训练日志目录，其中 `prepare_dataset.py` 需要原始 parquet 或可从 hf-mirror 重新下载；如只需要推理，直接使用仓库中的 `models/fashion_detector_18class.pth` 即可。

### 训练与测试指标

| 指标 | 数值 |
| --- | --- |
| 训练轮数 | 14 轮（10 轮冻结主干 + 4 轮解冻主干） |
| 训练耗时 | 约 13 分钟（RTX 4070 Laptop 8 GB） |
| 训练损失 | 1.075 → 0.605 |
| 验证集 mAP@0.5（116 张） | **0.330**（epoch 14） |
| 独立测试集 mAP@0.5（116 张） | **0.294** |
| 测试 AP 较高类别 | 连衣裙 0.780、裤子 0.704、鞋 0.627、上衣 0.531、包 0.415 |
| 测试 AP 较低 / 为 0 类别 | 腰带 0.082、头饰 0.066；连体裤 0.000、手套 0.000、手表 0.000 |

训练历史见 `results/train_history.json`，完整指标与逐类 AP 见 `results/train_metrics.json`。

## 可视化展示界面（桌面 GUI）

`gui_app.py` 用 Python 自带的 tkinter 编写，不需要额外安装界面库，Windows / macOS / Linux 通用。

### 怎么用（三步）

1. **安装依赖（首次一次）**：在项目目录执行 `pip install -r requirements.txt`
2. **启动界面**：执行 `python gui_app.py`（Windows 也可以直接双击 `启动界面.bat`）
3. **操作**：
   - 点「① 选择图片」选一张本地图片（启动时已自动载入示例图 `examples/01_street_suit.jpg`，也可以直接点运行）；
   - 点「② 开始检测与解析」，等待右侧出现结果（有 NVIDIA 显卡时自动用 CUDA，单图约 0.1～0.8 秒；纯 CPU 单图约 1.6～5 秒，视分辨率而定）；
   - 在「视图」下拉框切换：**融合结果 / 四宫格对比 / 衣着掩码**，结果图会随窗口自适应缩放。

结果自动保存到 `results/`：`{原图名}_fused.jpg`（融合结果）、`{原图名}_panel.jpg`（四宫格）、`{原图名}_mask.png`（衣着掩码）。底部状态栏显示检测到的 18 类类别与置信度、衣着像素占人物比例、推理耗时与保存位置。

### 小提示

- 首次运行会自动下载 DeepLabV3 的 VOC 权重（约 230 MB），需要联网并耐心等待；检测权重已在本地 `models/` 中，不联网也能用。
- 有 NVIDIA 显卡会自动使用 CUDA，没有显卡也能用 CPU 跑。
- 只想先看界面效果、不想等模型加载：执行 `python gui_app.py --preview`，会直接读取 `results/01_street_suit_*` 的已有结果填到界面上。
- 键盘回车键等同于点击「开始检测与解析」。
- 若提示 `No module named 'torch'` 或 `'cv2'`，说明当前 Python 还没装依赖，请用同一个 Python 执行 `pip install -r requirements.txt`。

### 命令行参数

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `--input` | `examples` | 单张图片路径，或图片目录 |
| `--output` | `results` | 结果输出目录 |
| `--score-thresh` | `0.5` | 检测置信度阈值，调低可检出更多候选 |
| `--device` | `auto` | `auto` / `cpu` / `cuda`，有显卡时自动切换 |
| `--no-panel` | 关闭 | 不输出 2×2 四宫格对比图 |

## 技术方案

**检测支路（自训练）**：`fashion_model.build_detector()` 构建 Faster R-CNN（MobileNetV3-Large + FPN），输出 18 类 + 背景；`detect_and_parse.py` 加载 `models/fashion_detector_18class.pth`，按置信度阈值 0.5 保留检测框，并直接映射为 `top`、`dress`、`shoe`、`bag` 等 18 类英文标签（不再过滤 COCO 的 person / handbag 固定类别）。训练脚本为 `train_detector.py` 与 `finetune_detector.py`。

**解析支路（预训练 + 后处理）**：`torchvision.models.segmentation.deeplabv3_resnet50`（VOC 预训练，21 通道输出）。按 ImageNet 均值方差标准化后前向，通道维 `argmax` 得到逐像素类别图，索引 15 为 `person`。该支路不输出 18 类服饰，只提供人体范围。

**服装区域后处理**：VOC 模型的 `person` 覆盖整具身体（含皮肤、头发），直接当服装掩码会连脸和腿一起涂色。因此后处理分两步：

1. **头肩裁切**：统计人物掩码每一行的宽度，在人物高度 10%～32% 的范围内找最窄处作为颈部，再向下找到宽度明显变宽的肩部位置，把分界线以上整块去掉，避免浅色头发、眼镜和五官残留。
2. **纹理感知的肤色过滤**：按 HSV 阈值（色相 0～25 或 160～179、饱和度 40～180、明度 ≥ 90）得到身体区域的肤色候选，再计算灰度图的局部标准差（窗口边长取图像宽度的 0.9%，阈值 8.0）。皮肤通常平滑，而米白西装、亮片礼服、波点长裙等带纹理或印花的同色系衣物局部起伏更大，因此保留带纹理的候选、去掉平滑皮肤，并清理平滑皮肤边缘一圈的细碎残留；随后只保留面积不小于人物像素 5% 的连通块，最后用 5×5 椭圆开运算和 7×7 闭运算整理边界。

**可视化**：`rectangle` 画 18 类检测框（`fashion_model.COLORS` 固定配色）+ `addWeighted` 以 0.35 权重叠加橙色掩码 + `findContours` 描边 + 左下角类别统计图例，线宽与字号随图像尺寸自适应。图形界面在此基础上增加左右对照、视图切换与结果自动保存。

## 实验环境与结果

| 项目 | 配置 |
| --- | --- |
| 系统 | Windows 11（UEFI + GPT） |
| CPU | AMD Ryzen 9 7940HX（16 核 32 线程） |
| 内存 / 显卡 | 16 GB / NVIDIA GeForce RTX 4070 Laptop 8 GB |
| Python | 3.13 |
| 框架 | PyTorch 2.9.1+cu128 / torchvision 0.24.1+cu128 |
| 检测权重 | 自训练 `models/fashion_detector_18class.pth`（72.9 MB） |
| 分割权重 | DeepLabV3 ResNet-50（VOC 预训练） |

六张演示测试图实测（RTX 4070 Laptop GPU，自训练 18 类模型）：

| 测试图 | 分辨率 | 主要检测结果（置信度） | 衣着占比 | 耗时/s |
| --- | --- | --- | --- | --- |
| 01_street_suit | 480×720 | shoe(0.945)、top(0.712)、dress(0.534) 等 6 个 | 0.682 | 0.50 |
| 02_street_jumpsuit | 667×1000 | shoe(0.986)、dress(0.780)、pants(0.697) 等 6 个 | 0.611 | 0.20 |
| 03_runway_gown | 1152×2048 | dress(0.753)、dress(0.723) | 0.439 | 0.74 |
| 04_indoor_dress | 320×320 | bag(0.947)、dress(0.682) | 0.830 | 0.08 |
| 05_street_jersey | 1072×1544 | shoe(0.994)、bag(0.987)、top(0.588)、pants(0.565) 等 7 个 | 0.522 | 0.44 |
| 06_studio_suit | 320×425 | shoe(0.913)、bag(0.878)、pants(0.848)、top(0.786) 等 7 个 | 0.874 | 0.08 |

六张图共检出 30 个 18 类框；GPU 平均耗时 0.34 s，同一张 01 号图在纯 CPU 上单图约 1.62 s。

## 已知局限

1. **语义粒度不完全对齐**：检测支路能输出 18 类边界框，但分割支路仍只取 `person`，没有为每个 18 类目标输出像素级掩码；例如 05 号手提包会被当作非皮肤区域留在橙色掩码内。
2. **小类别数据不足**：训练集只有 926 张，连体裤、手套、手表分别只有 21、31、84 个框，测试 AP 为 0；腰带、头饰也偏低。测试集 116 张，指标存在一定波动。
3. **后处理仍有残留**：纹理感知过滤已能保住米白、亮片和波点类衣物，但 02 号工装胸口仍有一小块皮肤被保留；03 号礼服下摆漏检是 DeepLabV3 的 `person` 掩码本身只到裙身上半，后处理无法补回。
4. **边界与多人遮挡**：DeepLabV3 输出步长为 8，边缘存在 1～3 像素抖动；多人相互遮挡时容易粘连，因此演示图均为单人。

## 改进方向

- 扩充训练数据（Fashionpedia 训练集或其他公开时尚检测数据），对稀有类别过采样、做复制粘贴增强；
- 换用 LIP / ATR / CIHP 等带服装像素标注的数据训练解析模型（SCHP、Graphonomy），或改用 Mask R-CNN 输出 18 类实例掩码；
- 在后处理中引入更细的皮肤分割或人体解析先验，减少对平滑同色系区域和配饰的误判；
- 串联“检测 → 解析 → 属性预测”，形成完整的时尚分析链路。

## 文档

- 课程论文：`时尚智能-课程论文.docx`（含 4 幅图 5 张表、12 篇参考文献）
- 答辩 PPT：`时尚智能-答辩PPT.pptx`（12 页，含数据准备、自训练过程、实测结果、开源仓库与界面、队伍分工，每页带讲稿备注）
- 答辩讲解稿：`时尚智能-答辩PPT讲解稿.docx`（按 12 页顺序整理，约 9 分钟，附 6 个备答问题）
- 流程图 / 截图：`docs/` 下 `fig_flow.png`（系统流程）、`fig_code.png`（关键代码）、`fig_data.png`（数据准备与类别归并流程）、`repo_github.png`（GitHub 仓库截图）、`fig_ui.png`（界面截图）、`fig_six_row.png`（六图横排对比）

重新生成文档与配图：

```bash
python make_figures.py     # 流程图 + 代码截图（需要 matplotlib）
python make_data_fig.py    # 数据准备流程图（需要 matplotlib）
python make_six_row.py     # 六图横排对比（需要 pillow）
python build_paper.py      # 论文 Word
python build_ppt.py        # 答辩 PPT
python build_ppt_script.py # 答辩讲解稿 Word
python make_ui_shot.py     # 界面截图（需要 tkinter 与真实桌面会话）
```

## 小组分工

| 成员 | 主要工作 | 共计投入 |
| --- | --- | --- |
| 史博磊 | 1158 张数据整理、18 类检测模型训练与调参、检测与分割代码实现 | 22 小时 |
| 孙世全 | 选题调研、论文撰写与排版、参考文献整理 | 21 小时 |
| 匡宇 | 演示测试、结果可视化、答辩 PPT 与仓库维护 | 22 小时 |

## 说明

- 本仓库仅用于课程学习与演示。检测模型以 COCO 预训练权重作为初始化，在 Fashionpedia 子集上由本项目自行微调得到（`models/fashion_detector_18class.pth`）；分割模型为 torchvision 的 VOC 预训练 DeepLabV3。
- `data/fp1158/` 来自 Fashionpedia 验证集划分（CC BY 4.0），标注未手工重标；`examples/` 中 6 张演示图来自公开时尚摄影图片，仅作教学演示，版权归原作者所有。
- `data/fp300/` 为早期 46 类、300 张版本，仅作 legacy 保留，不参与本次 18 类训练与评测。