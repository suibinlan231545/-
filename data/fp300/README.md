# 扩展数据集：Fashionpedia 验证集子集（300 张）

本目录是课程项目「基于预训练模型的时尚图像服装检测与解析演示系统」的扩展数据集，用于扩大数据规模，可作为后续模型训练/微调或批量测试使用。原有的 6 张自采演示图仍放在 `examples/`，论文和 PPT 中的实测指标对应的是那 6 张图。

## 来源与许可

- 数据集：Fashionpedia（ECCV 2020），下载自 ModelScope `AI-ModelScope/fashionpedia` 的 validation 划分（原始 val 共 1158 张）。
- 抽取方式：筛选目标数不少于 3 且包含服饰主体类别的图片，用固定随机种子（2026）打乱后取前 300 张，保证可复现。
- 许可：CC BY 4.0（以源数据集发布页为准）。
- 引用：Jia M., Zhou M., Shi M., et al. Fashionpedia: Ontology, Segmentation, and an Attribute Localization Dataset. ECCV 2020.

## 目录内容

| 文件 | 说明 |
| --- | --- |
| `images/fp_0001.jpg` ～ `fp_0300.jpg` | 300 张时尚穿搭图片，覆盖街头、秀场、棚拍等场景 |
| `annotations_coco.json` | COCO 格式检测框标注：`images`、`annotations`、`categories`；`bbox` 为 `[x, y, w, h]` |
| `dataset_manifest.csv` | 每张图的编号、文件名、原始 image_id、尺寸、目标数、类别列表及粗分类 |
| `../annotation_guide.md` | 打标规范与人工打标流程（原有 6 张演示图用） |

## 数据规模

- 图片：300 张，约 21.8 MB
- 标注框：2449 个
- 类别：Fashionpedia 46 类（如 `dress`、`shoe`、`bag, wallet`、`top, t-shirt, sweatshirt`、`pants`、`sleeve`、`neckline` 等），既包含服装主体类别，也包含领口、袖子、口袋等服装细节类别
- 分辨率：图片最长边不超过 1024 像素（源数据已缩放）

## 标注说明

这 300 张的标注框来自 Fashionpedia 官方标注（bbox 格式由 `[x1, y1, x2, y2]` 转为 COCO 的 `[x, y, w, h]`），**不是小组成员重新手工打标的**。如果老师要求展示“自己人工打标”的数据，可以以本目录为待标注图片池，用 LabelImg/LabelMe 按 `data/annotation_guide.md` 的规范重新标注或抽检修正；时间估算见该说明文档。

## 快速检查

```python
import json
d = json.load(open('annotations_coco.json', encoding='utf-8'))
print(len(d['images']), len(d['annotations']), len(d['categories']))
```