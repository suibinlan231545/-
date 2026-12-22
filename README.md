# 基于预训练模型的时尚图像服装检测与解析演示系统

> 《时尚智能：理论、技术及应用》课程项目 —— 用 Faster R-CNN 回答“衣服在哪里”，用 DeepLabV3 回答“哪些像素属于人”，再用头肩裁切与纹理感知的肤色过滤把人体收缩为衣着区域，最终输出一张“检测框 + 半透明掩码 + 轮廓”的融合结果图，另配一个可直接操作的桌面可视化界面。

## 效果一览

可视化界面（选择图片 → 一键检测解析 → 切换视图）：

![可视化界面](docs/fig_ui.png)

六张不同风格时尚图像的融合结果（检测框 + 衣着掩码）：

![融合结果总览](results/gallery_fused.jpg)

单图四视图对比（原图 / 检测 / 分割 / 融合）：

![四宫格对比](results/01_street_suit_panel.jpg)

## 目录结构

```
.
├── gui_app.py               # 可视化展示界面（tkinter 桌面 GUI）
├── 启动界面.bat             # Windows 双击启动界面（可选）
├── detect_and_parse.py      # 主程序：检测 + 分割 + 融合可视化
├── make_gallery.py          # 把多张结果拼成一张总览图
├── make_figures.py          # 生成流程图与代码截图（论文用）
├── make_data_fig.py         # 生成数据准备流程图
├── make_six_row.py          # 生成六图横排对比图
├── make_ui_shot.py          # 生成界面截图（需要真实桌面会话）
├── build_paper.py           # 生成课程论文 Word
├── build_ppt.py             # 生成答辩 PPT
├── build_ppt_script.py      # 生成答辩 PPT 讲解稿 Word
├── requirements.txt
├── examples/                # 6 张测试图片
├── results/                 # 运行输出（融合图 / 四宫格 / 掩码）
├── data/                    # 数据清单与标注规范
│   ├── dataset_manifest.csv
│   ├── annotation_guide.md
│   └── fp300/               # 扩展数据集：300 张带框标注图片
│       ├── images/          # fp_0001.jpg ～ fp_0300.jpg
│       ├── annotations_coco.json
│       ├── dataset_manifest.csv
│       └── README.md
├── docs/                    # 流程图、代码截图、仓库截图、界面截图、数据流程图
├── 时尚智能-课程论文.docx
├── 时尚智能-答辩PPT.pptx
└── 时尚智能-答辩PPT讲解稿.docx
```

## 快速开始

```bash
# 1. 安装依赖（CPU 版即可，无需显卡）
pip install -r requirements.txt

# 2. 启动可视化界面（推荐演示用）
python gui_app.py

# 3. 或者用命令行批量处理 examples/ 下所有图片
python detect_and_parse.py --input examples --output results

# 4. 生成总览图
python make_gallery.py --results results --out results/gallery_fused.jpg --cols 3

# 5. 处理单张图片
python detect_and_parse.py --input examples/01_street_suit.jpg --output results
```

首次运行会自动下载预训练权重（Faster R-CNN 约 160 MB，DeepLabV3 约 230 MB），之后走本地缓存。

## 可视化展示界面（桌面 GUI）

`gui_app.py` 用 Python 自带的 tkinter 编写，不需要额外安装界面库，Windows / macOS / Linux 通用。

### 怎么用（三步）

1. **安装依赖（首次一次）**：在项目目录执行 `pip install -r requirements.txt`
2. **启动界面**：执行 `python gui_app.py`（Windows 也可以直接双击 `启动界面.bat`）
3. **操作**：
   - 点「① 选择图片」选一张本地图片（启动时已自动载入示例图 `examples/01_street_suit.jpg`，也可以直接点运行）；
   - 点「② 开始检测与解析」，等待右侧出现结果（首次会下载权重，之后加载约 10 秒；纯 CPU 单图约 2～13 秒）；
   - 在「视图」下拉框切换：**融合结果 / 四宫格对比 / 衣着掩码**，结果图会随窗口自适应缩放。

结果自动保存到 `results/`：`{原图名}_fused.jpg`（融合结果）、`{原图名}_panel.jpg`（四宫格）、`{原图名}_mask.png`（衣着掩码）。底部状态栏显示检测到的类别与置信度、衣着像素占 person 比例、推理耗时与保存位置。

### 小提示

- 首次点击「开始检测与解析」会自动下载约 390 MB 权重，需要联网并耐心等待；之后走本地缓存。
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

## 数据准备与标注

本项目采用公开预训练模型做**零训练推理**，6 张测试图只作测试与人工核对，不参与模型训练。数据准备分五步（详见 `docs/fig_data.png` 与 `data/annotation_guide.md`）：

1. **收集**：从公开渠道选取 6 张不同场景的时尚穿搭图，覆盖街头（3 张）、秀场、室内、棚拍 4 类场景。
2. **清洗整理**：统一命名为 `01`～`06` 加英文描述，统一为 JPG，逐张核对可读、无重复。
3. **人工打标**：
   - 检测框用 **LabelImg**：按 `W` 拉矩形框，框紧目标、贴边不留白；人物标 `person`、手提包标 `handbag`，存为 VOC XML；
   - 服饰多边形用 **LabelMe**：沿衣物边缘描点，标 外套 / 连衣裙 / 上衣 / 下装 / 连体裤 / 鞋 / 包，存为 JSON；
   - 质检由另一名成员交叉互查。
4. **格式转换**：检测框 → COCO JSON / VOC XML；多边形 JSON → 掩码 PNG（像素值即类别编号）。
5. **划分与输入**：6 张全部作为测试集；检测输入做 RGB + ToTensor，分割输入另做 ImageNet 均值方差标准化。

数据清单见 [`data/dataset_manifest.csv`](data/dataset_manifest.csv)，标注规范见 [`data/annotation_guide.md`](data/annotation_guide.md)。

### 扩展数据集（300 张）

在原有 6 张自采演示图之外，另整理了 **300 张扩展数据集图片**（公开许可），存放在 `data/fp300/`：

- `data/fp300/images/`：`fp_0001.jpg`～`fp_0300.jpg`，共 300 张，全部为人物穿搭图；
- `data/fp300/annotations_coco.json`：COCO 格式标注，共 2449 个检测框，涵盖 46 类服饰/配饰/服装细节标签（如 dress、shoe、bag、top 等）；
- `data/fp300/dataset_manifest.csv`：每张图的尺寸、目标数、类别与粗分类标签；
- `data/fp300/README.md`：许可、字段说明与使用方式。

说明：这 300 张扩展集用于扩大数据规模、做后续训练/测试，论文和 PPT 中现有的 6 张自采图实测指标仍只对应那 6 张图。答辩时数据集规模按 306 张计（6 张自采演示图 + 300 张扩展数据集图片）。

## 技术方案

**检测支路**：`torchvision.models.detection.fasterrcnn_resnet50_fpn`（COCO 预训练）。主干 ResNet-50 + FPN 输出多尺度特征，RPN 生成候选框，RoI 特征经检测头完成分类与回归。代码只保留与穿着/配饰相关的类别：`person`、`backpack`、`handbag`、`tie`、`suitcase`、`umbrella`。

**解析支路**：`torchvision.models.segmentation.deeplabv3_resnet50`（VOC 预训练，21 通道输出）。按 ImageNet 均值方差标准化后前向，通道维 `argmax` 得到逐像素类别图，索引 15 为 `person`。

**服装区域后处理**：VOC 模型的 `person` 覆盖整具身体（含皮肤、头发），直接当服装掩码会连脸和腿一起涂色。因此后处理分两步：

1. **头肩裁切**：统计人物掩码每一行的宽度，在人物高度 10%～32% 的范围内找最窄处作为颈部，再向下找到宽度明显变宽的肩部位置，把分界线以上整块去掉，避免浅色头发、眼镜和五官残留。
2. **纹理感知的肤色过滤**：按 HSV 阈值（色相 0～25 或 160～179、饱和度 40～180、明度 ≥ 90）得到身体区域的肤色候选，再计算灰度图的局部标准差（窗口边长取图像宽度的 0.9%，阈值 8.0）。皮肤通常平滑，而米白西装、亮片礼服、波点长裙等带纹理或印花的同色系衣物局部起伏更大，因此保留带纹理的候选、去掉平滑皮肤，并清理平滑皮肤边缘一圈的细碎残留；随后只保留面积不小于人物像素 5% 的连通块，最后用 5×5 椭圆开运算和 7×7 闭运算整理边界。

**可视化**：`rectangle` 画框（按类别配色）+ `addWeighted` 以 0.35 权重叠加橙色掩码 + `findContours` 描边 + 左下角类别统计图例，线宽与字号随图像尺寸自适应。图形界面在此基础上增加左右对照、视图切换与结果自动保存。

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
| 01_street_suit | 480×720 | person(0.999) | 0.682 | 3.06 |
| 02_street_jumpsuit | 667×1000 | person(0.998) | 0.611 | 4.28 |
| 03_runway_gown | 1152×2048 | person(0.992) | 0.439 | 13.34 |
| 04_indoor_dress | 320×320 | person(0.979)、handbag(0.979) | 0.830 | 1.57 |
| 05_street_jersey | 1072×1544 | person(0.999)、handbag(0.959, 0.560) | 0.522 | 7.96 |
| 06_studio_suit | 320×425 | person(0.999)、handbag(0.976) | 0.874 | 1.96 |

平均单图耗时 5.4 s，耗时与分辨率近似成正比。

## 已知局限

1. **语义粒度不足**：VOC 只有 20 类，只能区分“人 / 背景”，无法输出上衣、裤子、裙、鞋等细分类别，与真正的服装解析仍有差距。
2. **后处理仍有残留**：改进后的纹理感知过滤已能保住米白、亮片和波点类衣物，但 02 号工装胸口仍有一小块肤色被保留，05 号手提包也被当作非皮肤区域留在掩码中；03 号礼服下摆漏检是 DeepLabV3 的 `person` 掩码本身只到裙身上半，后处理无法补回。
3. **边界粗糙**：DeepLabV3 输出步长为 8，边缘存在 1～3 像素抖动。
4. **多人遮挡**：VOC 模型对相互遮挡的人物容易产生粘连掩码，因此未纳入多人测试图。

## 改进方向

- 换用 LIP / ATR / CIHP 数据集训练的解析模型（SCHP、Graphonomy），直接输出 20 类以上服饰标签；
- 用 Mask R-CNN 替代检测模型，每个目标自带独立掩码，天然处理多人场景；
- 在后处理中引入更细的皮肤分割或人体解析先验（如颜色聚类、GrabCut 或轻量人体解析模型），减少对平滑同色系区域和配饰的误判；
- 串联“检测 → 解析 → 属性预测”，形成完整的时尚分析链路。

## 文档

- 课程论文：`时尚智能-课程论文.docx`（含 4 幅图 3 张表、10 篇参考文献）
- 答辩 PPT：`时尚智能-答辩PPT.pptx`（13 页，含数据准备、GitHub 仓库截图、可视化界面与队伍分工，每页带讲稿备注）
- 答辩讲解稿：`时尚智能-答辩PPT讲解稿.docx`（按 13 页顺序整理，约 9 分钟，附 4 个备答问题）
- 流程图 / 截图：`docs/` 下 `fig_flow.png`（系统流程）、`fig_code.png`（关键代码）、`fig_data.png`（数据准备与打标流程）、`repo_github.png`（GitHub 仓库截图）、`fig_ui.png`（界面截图）、`fig_six_row.png`（六图横排对比）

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
| 史博磊 | 检测与分割代码实现、头肩裁切与纹理感知肤色过滤调参 | 22 小时 |
| 孙世全 | 选题调研、论文撰写、参考文献整理 | 21 小时 |
| 匡宇 | 测试图收集、结果可视化、答辩 PPT 与仓库维护 | 22 小时 |

## 说明

- 本仓库仅用于课程学习与演示，所有模型权重来自 torchvision 官方预训练模型，未做任何再训练。
- `examples/` 中的测试图片来自公开时尚摄影图片，仅作教学演示使用，版权归原作者所有。