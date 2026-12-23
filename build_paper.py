# -*- coding: utf-8 -*-
"""生成课程论文 Word 文档（含自己训练 18 类检测器、真实运行结果图与统计表）。"""

import os
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

BASE = os.path.dirname(os.path.abspath(__file__))
DOCS = os.path.join(BASE, 'docs')
RESULTS = os.path.join(BASE, 'results')


def set_cn_font(run, name='宋体', size=12, bold=False, color=None):
    run.font.name = name
    run.font.size = Pt(size)
    run.font.bold = bold
    if color:
        run.font.color.rgb = color
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn('w:rFonts'))
    if rfonts is None:
        rfonts = OxmlElement('w:rFonts')
        rpr.append(rfonts)
    rfonts.set(qn('w:eastAsia'), name)
    rfonts.set(qn('w:ascii'), name if name in ('宋体', '黑体') else 'Times New Roman')


def body(doc, text, indent=True, size=12, spacing=1.5, align=WD_ALIGN_PARAGRAPH.JUSTIFY):
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = spacing
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    if indent:
        p.paragraph_format.first_line_indent = Pt(size * 2)
    p.alignment = align
    run = p.add_run(text)
    set_cn_font(run, '宋体', size)
    return p


def heading(doc, text, level=1):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.5
    run = p.add_run(text)
    if level == 1:
        set_cn_font(run, '黑体', 14, bold=True)
    else:
        set_cn_font(run, '黑体', 12, bold=True)
    return p


def caption(doc, text, size=10.5):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(3)
    p.paragraph_format.space_after = Pt(9)
    run = p.add_run(text)
    set_cn_font(run, '宋体', size)
    return p


def add_image(doc, path, width_cm=14.5):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(3)
    p.add_run().add_picture(path, width=Cm(width_cm))
    return p


def three_line_table(doc, headers, rows):
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = True
    hdr = table.rows[0].cells
    for i, h in enumerate(headers):
        hdr[i].text = ''
        run = hdr[i].paragraphs[0].add_run(h)
        set_cn_font(run, '黑体', 10.5, bold=True)
        hdr[i].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
    for r in rows:
        cells = table.add_row().cells
        for i, v in enumerate(r):
            cells[i].text = ''
            run = cells[i].paragraphs[0].add_run(str(v))
            set_cn_font(run, '宋体', 10.5)
            cells[i].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
    for idx, row in enumerate(table.rows):
        trPr = row._tr.get_or_add_trPr()
        trPr.append(OxmlElement('w:cantSplit'))
        if idx == 0:
            trPr.append(OxmlElement('w:tblHeader'))
    tbl = table._tbl
    borders = OxmlElement('w:tblBorders')
    for edge, sz in (('top', 12), ('bottom', 12), ('insideH', 6)):
        el = OxmlElement(f'w:{edge}')
        el.set(qn('w:val'), 'single')
        el.set(qn('w:sz'), str(sz))
        el.set(qn('w:color'), '000000')
        borders.append(el)
    for edge in ('left', 'right', 'insideV'):
        el = OxmlElement(f'w:{edge}')
        el.set(qn('w:val'), 'none')
        borders.append(el)
    tbl.tblPr.append(borders)
    return table


def build():
    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(2.54)
    sec.bottom_margin = Cm(2.54)
    sec.left_margin = Cm(3.0)
    sec.right_margin = Cm(3.0)

    # 标题与作者
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(18)
    run = p.add_run('基于自训练 18 类检测器的时尚图像服装检测与解析系统')
    set_cn_font(run, '黑体', 18, bold=True)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(16)
    run = p.add_run('史博磊    孙世全    匡宇')
    set_cn_font(run, '宋体', 12)

    # 摘要
    heading(doc, '摘  要', 1)
    body(doc, '本文在课程第 3 章目标检测与服装解析的基础上，把原先“直接调用预训练模型”的演示系统升级为“自己训练 18 类检测器 + 预训练分割模型”的系统。检测侧从公开时尚标注数据 Fashionpedia 的 1158 张验证集图片中整理出 18 个主要服饰与配饰类别（共 4680 个检测框），按 926/116/116 划分训练、验证和测试集，并在 COCO 预训练权重的基础上自己微调了 Faster R-CNN（MobileNetV3-Large + FPN）：先冻结主干训练 10 轮，再冻结 BatchNorm 统计量、解冻主干继续微调 4 轮。最终模型在验证集上的 mAP@0.5 为 0.330，在独立测试集上的 mAP@0.5 为 0.294，其中连衣裙 0.780、裤子 0.704、鞋 0.627、上衣 0.531、包 0.415 的效果相对较好。分割侧仍使用 VOC 预训练的 DeepLabV3 提取 person 区域，再通过头肩裁切和纹理感知肤色过滤得到衣着掩码，与检测框、半透明掩码和轮廓叠加后输出融合结果图。系统另配 tkinter 桌面界面和批量脚本；在 6 张独立演示图上，GPU 单图推理耗时 0.08～0.74 s，平均 0.34 s，检出鞋、连衣裙、上衣、裤子、包等类别，衣着像素占比为 0.439～0.874。实验同时暴露了小样本、类别不均衡和细粒度像素解析不足等问题，可作为后续改进依据。')

    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_before = Pt(9)
    run = p.add_run('关键词：')
    set_cn_font(run, '黑体', 12, bold=True)
    run2 = p.add_run('时尚智能；目标检测；自训练模型；Faster R-CNN；MobileNetV3；DeepLabV3；服装解析')
    set_cn_font(run2, '宋体', 12)

    # 一、引言
    heading(doc, '一、引言', 1)
    heading(doc, '1.1  研究背景', 2)
    body(doc, '课程第 1 章指出，“时尚 + 智能”的协同发展已经从概念走向产业落地：在设计端，人工智能可以从海量在线时尚图片中感知流行趋势；在生产端，厂商通过收集和分析时尚数据实现精准的市场定位；在零售端，平台依据消费者的浏览与购买偏好提供个性化推荐；对消费者而言，最关心的是“如何穿得合适又时尚”。这些环节的共同底座，是对图像中服装的“看得见、分得清”，也就是服装检测与服装解析。')
    body(doc, '课程第 3 章把时尚分析的基础任务归纳为服装检测、服装解析、服装属性预测与时尚检索等几类。服装检测着重定位图像中关注目标的位置，通常输出边界框、类别和置信度；服装解析则要给图片中人物的穿着做“像素级”的区分，精确标出“这片像素是 T 恤”“那片像素是牛仔裤”。从技术谱系看，服装检测对应目标检测，服装解析对应面向服饰的语义分割或人体解析。')

    heading(doc, '1.2  本项目的定位与工作', 2)
    body(doc, '本项目最初版本只调用 COCO 预训练的 Faster R-CNN 和 VOC 预训练的 DeepLabV3 做零训练推理，只能检测 person、handbag 等少数 COCO 类别，语义粒度明显不够。按照本次“自己训练模型、图片池达到 1000 多张、检测类别增加到 18 个左右”的要求，本文对系统进行了重构，主要完成四项工作：')
    body(doc, '（1）整理 1158 张 18 类检测数据集。数据来自公开时尚标注数据集 Fashionpedia 的验证集划分（CC BY 4.0 许可），原始有 46 类服饰、配饰和服装细节标签；本文将其归并为 18 个主要检测类别，保留 4680 个有效检测框，并按 8:1:1 划分为 926 张训练、116 张验证和 116 张测试图片；另有 6 张公开渠道演示图单独作为最终可视化测试，不与训练池重复。', indent=True)
    body(doc, '（2）自己训练 18 类检测模型。检测主干采用 Faster R-CNN + MobileNetV3-Large + FPN，以 COCO 预训练权重作为初始化，在 1158 张数据集上分两阶段微调：前 10 轮冻结主干只训练 RPN 与 RoI 检测头，后 4 轮冻结 BatchNorm 统计量并解冻主干继续微调，得到 18 类 + 背景共 19 类输出的自训练检测器。', indent=True)
    body(doc, '（3）保留并衔接分割与后处理支路。分割侧继续使用 VOC 预训练的 DeepLabV3 提取 person 区域，再用头肩裁切和纹理感知肤色过滤把人体区域收缩为衣着掩码；检测侧的 18 类框与分割掩码在可视化层融合。', indent=True)
    body(doc, '（4）实现桌面界面与可复现流程。给定图片或目录即可输出融合图、四宫格对比图和二值掩码，GUI 支持选图、一键运行和视图切换；训练脚本、模型权重、数据清单、论文与 PPT 生成脚本均放在仓库中。', indent=True)

    # 二、相关技术
    heading(doc, '二、相关技术介绍', 1)
    heading(doc, '2.1  目标检测与迁移学习', 2)
    body(doc, '课程第 3 章指出，当前具有代表性的检测方法主要分为一阶段和二阶段两类：一阶段直接在特征图上回归类别与框，速度快；二阶段先产生候选区域，再逐个精细分类与回归，精度更稳。本文使用的 Faster R-CNN 属于二阶段检测器，其核心是用区域建议网络 RPN 替代外部候选框算法，使检测端到端完成。结构上包括主干网络、RPN、RoI 对齐和检测头四部分：主干提取多尺度特征，RPN 在特征图上铺设锚框并给出前景得分与框修正量，RoI 对齐把候选区域统一到固定尺寸，检测头完成类别分类与边界框回归。')
    body(doc, '考虑到本机显存为 8 GB，且训练集只有 926 张，本文选择轻量主干 MobileNetV3-Large 加 FPN，而不是更重的 ResNet-50。MobileNetV3 使用深度可分离卷积和轻量注意力模块，参数量和计算量都较小，配合 FPN 仍能融合浅层细节与深层语义。本文没有从随机初始化开始训练，而是加载 torchvision 提供的 COCO 预训练 Faster R-CNN 权重作为初始化：COCO 有 80 类常见物体，模型已经学到通用的边缘、纹理和物体形状特征；把最后的分类头替换为 18 类 + 背景共 19 类后，再用自己的 Fashionpedia 子集微调，这种“预训练初始化 + 目标任务微调”的方式就是迁移学习。')
    body(doc, 'Faster R-CNN 在训练时的损失由 RPN 的前景/背景分类损失、框回归损失以及 RoI 头的分类损失、框回归损失相加组成。对 18 类任务，数据中还存在明显类别不均衡：鞋最多（1566 个框），连体裤、手套、围巾等只有几十个框，因此小类别召回率偏低是预期现象，后文结果分析会具体说明。')

    heading(doc, '2.2  服装解析：作为特例的语义分割', 2)
    body(doc, '语义分割要求为每个像素预测类别标签，是比检测更细的像素级分类。课程第 3 章介绍了服装解析的两条路线：传统方法以条件随机场 CRF 为代表，先用人体姿态估计得到头、肩、膝等关键点，再以少量超像素为基本单元，用一元势函数描述单个超像素的类别倾向、用成对势函数保持空间一致性；深度学习路线则以全卷积网络为基础，演进到 DeepLab 系列。')
    body(doc, 'DeepLab 系列的关键设计有三点：把全连接层换成卷积层得到全卷积结构；使用空洞卷积在不增加参数量的前提下扩大感受野；使用 ASPP 空间金字塔池化，用不同空洞率的并行分支捕捉多尺度上下文。DeepLabV3 进一步在 ASPP 中加入全局平均池化分支与批归一化。本文使用的 deeplabv3_resnet50 是在 PASCAL VOC 20 类上预训练的版本，输出 21 通道类别得分图，取通道维 argmax 得到逐像素类别索引，其中索引 15 对应 person。由于 VOC 没有上衣、裤子、裙等类别，本文不把分割模型当作最终服装分类器，而是把 person 掩码作为服装区域的初始范围，再用后处理收缩为衣着掩码。')

    heading(doc, '2.3  可视化方法', 2)
    body(doc, '可视化的目标不是“好看”，而是“可判读”。本文采用三层叠加：第一层用 OpenCV 的 rectangle 绘制检测框，按 18 个类别固定颜色，框上方写“类别: 置信度”；第二层把服装掩码以橙色、按 0.35 的权重与原图加权融合，既标出衣着位置，又不遮住衣服本身的纹理与颜色；第三层用 findContours 和 drawContours 勾出掩码外轮廓。左下角另加白色图例块，统计各类别数量。由于 OpenCV putText 不直接支持中文，图上类别标签保留英文名，正文和论文给出中英文对照。')

    # 三、系统实现
    heading(doc, '三、系统实现', 1)
    heading(doc, '3.1  总体流程', 2)
    body(doc, '系统总体流程如图 1 所示。输入图像先统一做 RGB 转换与 ToTensor，随后分两路并行：左路送入自己训练的 18 类 Faster R-CNN 检测器，得到 18 类检测框、类别与置信度；右路送入 DeepLabV3 得到逐像素类别图，再把 person 区域经头肩裁切与纹理感知肤色过滤收缩为衣着掩码；两路结果最后在可视化模块中叠加，输出融合图。需要说明的是，检测支路已经能输出鞋、包、连衣裙、上衣等 18 类边界框，但分割支路仍然是 VOC 的 person 掩码加规则后处理，因此“18 类框”和“像素级衣着掩码”的语义粒度并不相同，这一点在后文局限中会明确说明。')
    add_image(doc, os.path.join(DOCS, 'fig_flow.png'), 13.5)
    caption(doc, '图 1  系统总体处理流程')

    heading(doc, '3.2  运行环境与依赖', 2)
    body(doc, '实验环境如表 1 所示。训练和推理均在带有 NVIDIA GeForce RTX 4070 Laptop GPU（8 GB 显存）的 Windows 11 笔记本上完成；PyTorch 使用 2.9.1+cu128，torchvision 使用 0.24.1+cu128，Python 为 3.13。数据整理、可视化和文档生成使用 OpenCV、NumPy、Pillow、python-docx 与 python-pptx。')
    three_line_table(doc, ['项目', '配置'], [
        ['操作系统', 'Windows 11（UEFI + GPT）'],
        ['处理器', 'AMD Ryzen 9 7940HX，16 核 32 线程'],
        ['内存 / 显卡', '16 GB / NVIDIA GeForce RTX 4070 Laptop 8 GB'],
        ['Python', '3.13'],
        ['深度学习框架', 'PyTorch 2.9.1+cu128 / torchvision 0.24.1+cu128'],
        ['图像处理', 'OpenCV 4.x、NumPy、Pillow'],
        ['初始权重', 'COCO 预训练 fasterrcnn_mobilenet_v3_large_fpn（仅作初始化）'],
        ['自训练权重', 'models/fashion_detector_18class.pth（约 72.9 MB）'],
    ])
    caption(doc, '表 1  实验环境与依赖配置')

    heading(doc, '3.3  数据集构建与类别归并', 2)
    body(doc, '数据来源为 Fashionpedia 验证集划分，共 1158 张图片，采用 CC BY 4.0 许可，仅用于课程学习与演示。Fashionpedia 原始标注有 46 类，既包含服装主体类别，也包含领口、袖口、口袋、拉链等服装细节类别；直接做 46 类检测会引入大量细碎且重叠的框，因此本文将其归并为 18 个主要类别：上衣（合并 shirt/blouse、top/t-shirt/sweatshirt、sweater、cardigan、vest）、夹克（jacket）、大衣/斗篷（coat、cape）、连衣裙（dress）、连体裤（jumpsuit）、裤子（pants）、短裤（shorts）、裙子（skirt）、鞋（shoe）、袜子/打底裤（leg warmer、tights/stockings、sock）、包（bag/wallet）、腰带（belt）、帽子（hat）、眼镜（glasses）、头饰（headwear）、手套（glove）、手表（watch）、围巾（scarf）。')
    body(doc, '标注框由原始坐标 [x1, y1, x2, y2] 转为 COCO 的 [x, y, w, h]，过滤越界框和宽高小于 1 像素的框，最终保留 4680 个有效框。固定随机种子 42，按 8:1:1 将 1158 张图片划分为 926 张训练、116 张验证和 116 张测试图片。另从公开渠道收集 6 张不同场景的时尚穿搭图（街头、秀场、室内、棚拍），只作为最终演示测试，不参与训练，且与 1158 张训练池的图片哈希完全不重复。18 类的标注数量如表 2 所示。')
    three_line_table(doc, ['类别', '中文', '框数', '类别', '中文', '框数'], [
        ['top', '上衣', 634, 'socks_tights', '袜子/打底裤', 223],
        ['jacket', '夹克', 183, 'bag', '包', 214],
        ['coat', '大衣/斗篷', 109, 'belt', '腰带', 164],
        ['dress', '连衣裙', 508, 'hat', '帽子', 74],
        ['jumpsuit', '连体裤', 21, 'glasses', '眼镜', 130],
        ['pants', '裤子', 314, 'headwear', '头饰', 109],
        ['shorts', '短裤', 106, 'glove', '手套', 31],
        ['skirt', '裙子', 162, 'watch', '手表', 84],
        ['shoe', '鞋', 1566, 'scarf', '围巾', 48],
    ])
    caption(doc, '表 2  18 个检测类别的标注框数量')

    heading(doc, '3.4  自训练检测模型', 2)
    body(doc, '检测模型采用 Faster R-CNN，主干为 MobileNetV3-Large + FPN，输入短边 640、长边不超过 960。加载 COCO 预训练权重后，将原 91 类检测头替换为 19 类（18 个服饰类别加背景）的 FastRCNNPredictor。第一阶段共训练 10 轮，冻结主干参数，只训练 RPN 与 RoI 头；使用 SGD 优化器，学习率 0.002，动量 0.9，权重衰减 5e-4，余弦退火调度，批大小 4，并开启 CUDA 混合精度。第一轮训练耗时约 65 s，之后每轮 45 s 左右，10 轮共约 8 分钟，训练损失从 1.075 降到 0.63 左右，验证集 mAP@0.5 从 0.170 提升到 0.319。')
    body(doc, '第二阶段解冻 MobileNetV3 主干继续微调 4 轮，同时冻结 BatchNorm 统计量，避免小批量训练破坏预训练特征；主干学习率设为 3e-5，检测头学习率设为 2e-4，其余设置不变。4 轮后验证集 mAP@0.5 提升到 0.330，训练损失降到 0.605。随后在 116 张独立测试集上评估，得到 mAP@0.5 为 0.294。各类别在测试集上的 AP@0.5 如表 3 所示，其中连衣裙 0.780、裤子 0.704、鞋 0.627、上衣 0.531、包 0.415 相对较好；连体裤、手套、手表在训练集中分别只有 21、31、84 个标注框，测试 AP 为 0，说明小类别还需要更多数据或重采样策略。')
    three_line_table(doc, ['类别', 'AP@0.5', '类别', 'AP@0.5', '类别', 'AP@0.5'], [
        ['dress', '0.780', 'shorts', '0.263', 'belt', '0.082'],
        ['pants', '0.704', 'hat', '0.235', 'headwear', '0.066'],
        ['shoe', '0.627', 'glasses', '0.220', 'jumpsuit', '0.000'],
        ['top', '0.531', 'scarf', '0.184', 'glove', '0.000'],
        ['bag', '0.415', 'socks_tights', '0.168', 'watch', '0.000'],
        ['skirt', '0.395', 'jacket', '0.347', '—', '—'],
        ['coat', '0.274', '—', '—', '—', '—'],
    ])
    caption(doc, '表 3  18 类检测模型在独立测试集上的 AP@0.5（测试集 mAP@0.5=0.294）')

    heading(doc, '3.5  检测模块实现', 2)
    body(doc, '推理时加载自己训练的 models/fashion_detector_18class.pth，模型切到 eval 模式并对图像做 ToTensor 转换，在 torch.no_grad() 下前向，取出 boxes、scores、labels 三个张量，按置信度阈值 0.5 过滤后，将标签索引映射为 18 个英文类别名（与中文对照见表 2）。与旧版不同，新版不再使用 COCO 的 person/handbag 等类别过滤，而是直接输出自己训练的 18 类结果；检测框颜色由 fashion_model.py 中的 COLORS 固定映射，方便多图对照。关键代码如图 2 所示，完整实现见仓库中的 detect_and_parse.py 与 fashion_model.py。')
    add_image(doc, os.path.join(DOCS, 'fig_code.png'), 15.0)
    caption(doc, '图 2  系统关键实现代码（节选）')

    heading(doc, '3.6  解析模块与服装区域后处理', 2)
    body(doc, '分割模块在 ToTensor 之后按 ImageNet 的均值方差做标准化（mean=[0.485, 0.456, 0.406]，std=[0.229, 0.224, 0.225]），否则预训练权重的统计假设被破坏，输出会明显退化。前向后取 out[0] 在通道维 argmax，得到与原图同尺寸的类别索引图。由于 VOC 模型的 person 类别覆盖整个身体（含皮肤、头发、手足），直接拿它当服装掩码会把脸部、手臂、小腿也涂上颜色。为此本文设计两步后处理。第一步是头肩裁切：统计人物掩码每一行的宽度，在人物高度 10%～32% 的范围内找最窄处作为颈部，再向下找到宽度明显变宽的肩部位置，把分界线以上整块去掉，这样不依赖发色阈值也能去掉浅色头发、眼镜和五官。第二步是纹理感知的肤色过滤：在身体区域内按 HSV 阈值（色相 0～25 或 160～179、饱和度 40～180、明度不低于 90）得到肤色候选，再计算灰度图的局部标准差（窗口边长取图像宽度的 0.9%，阈值 8.0）；皮肤通常平滑，而米白西装、亮片礼服、波点长裙等带纹理或同色系衣物局部起伏更大，因此保留带纹理的候选、去掉平滑皮肤，并清掉平滑皮肤边缘一圈的细碎残留；随后只保留面积不小于人物像素 5% 的候选连通块，最后用 5×5 椭圆开运算和 7×7 闭运算整理边界，得到衣着区域。该策略对米白、亮片和波点类衣物的漏检有所改善，但对完全平滑且颜色接近肤色的区域仍可能误删；如果人物掩码本身没有覆盖到裙摆，后处理也无法补回。')

    heading(doc, '3.7  融合可视化与批量输出', 2)
    body(doc, '融合模块先画 18 类检测框，再把衣着掩码以橙色叠加，最后描边并加图例。程序支持两种输入方式：传入单张图片，或传入目录批量处理。每张图输出三个文件：{name}_fused.jpg（融合结果）、{name}_panel.jpg（原图/检测/分割/融合四宫格）、{name}_mask.png（二值衣着掩码）。GUI 在此基础上增加左右原图与结果对照、三种视图切换和结果自动保存；make_gallery.py、make_six_row.py 可把多张融合结果拼成总览图，便于放进论文和答辩 PPT。')

    # 四、结果与分析
    heading(doc, '四、演示结果与分析', 1)
    heading(doc, '4.1  测试数据与设置', 2)
    body(doc, '最终演示测试使用 6 张独立图片，覆盖四种典型场景：街头斑马线通勤穿搭、街头连体工装、秀场香槟金亮片鱼尾礼服、室内粉色波点长裙、街头球衣短裤、棚拍黑色西装套装。所有图片保持原始分辨率输入，不做缩放；检测模型使用自己训练并保存的最佳权重，分割模型使用 VOC 预训练 DeepLabV3，推理设备为 RTX 4070 Laptop GPU。6 张图的实测结果如表 4 所示。')
    three_line_table(doc, ['测试图', '分辨率', '主要检测结果（置信度）', '衣着占比', '耗时/s'], [
        ['01_street_suit', '480×720', '共 6 个：shoe(0.945)、top(0.712)、dress(0.534)', '0.682', '0.50'],
        ['02_street_jumpsuit', '667×1000', '共 6 个：shoe(0.986)、dress(0.780)、pants(0.697)', '0.611', '0.20'],
        ['03_runway_gown', '1152×2048', '共 2 个：dress(0.753)、dress(0.723)', '0.439', '0.74'],
        ['04_indoor_dress', '320×320', '共 2 个：bag(0.947)、dress(0.682)', '0.830', '0.08'],
        ['05_street_jersey', '1072×1544', '共 7 个：shoe(0.994)、bag(0.987)、top(0.588)、pants(0.565)', '0.522', '0.44'],
        ['06_studio_suit', '320×425', '共 7 个：shoe(0.913)、bag(0.878)、pants(0.848)、top(0.786)', '0.874', '0.08'],
    ])
    caption(doc, '表 4  六张演示测试图的实测结果统计（RTX 4070 Laptop GPU）')

    heading(doc, '4.2  结果展示', 2)
    body(doc, '图 3 给出 01 号图的四宫格对比：左上是原图，右上是检测结果，可以看到自己训练的模型检出了 3 个鞋框、2 个上衣框和 1 个连衣裙框，最高置信度 shoe 为 0.945；左下是 DeepLabV3 的逐像素类别图（紫色区域为 person）；右下是融合结果，白色西装外套、黑色连衣裙与黑色单鞋被橙色掩码覆盖，脸部、头发和腿部基本未被涂色，说明头肩裁切与纹理感知肤色过滤仍发挥了作用。与旧版相比，检测框从单一 person 框变成了细分的上衣、连衣裙、鞋等类别框，信息量明显增加。')
    add_image(doc, os.path.join(RESULTS, '01_street_suit_panel.jpg'), 13.0)
    caption(doc, '图 3  单图四宫格对比（01_street_suit）')

    body(doc, '图 4 把 6 张图的融合结果拼在一起，可以直观比较不同风格、不同背景下的 18 类检测与衣着掩码效果。04、05、06 三张含包图片均检出 bag 框，置信度分别为 0.947、0.987 和 0.878；鞋类在 01、02、05、06 中稳定检出；连衣裙和裤子的框也与主要衣物位置基本吻合。')
    add_image(doc, os.path.join(RESULTS, 'gallery_fused.jpg'), 15.5)
    caption(doc, '图 4  六张测试图的融合结果总览')

    heading(doc, '4.3  效果分析', 2)
    body(doc, '（1）自训练检测器在主要类别上有效。116 张测试集的整体 mAP@0.5 为 0.294，其中连衣裙 0.780、裤子 0.704、鞋 0.627、上衣 0.531、包 0.415，说明仅用 926 张训练图和 14 轮微调，模型已经能从 COCO 通用权重迁移到时尚领域并输出 18 类框。6 张演示图中，04、05、06 三张含包图全部检出包，05 号还检出了 2 个 bag 框；01、02、05、06 均检出鞋，说明包和鞋不再依赖 COCO 的 handbag 单类，而是由自己训练的 18 类检测头给出。')
    body(doc, '（2）小类别和细粒度配饰仍是短板。测试集上连体裤、手套、手表的 AP 为 0，腰带 0.082、头饰 0.066；训练集中连体裤只有 21 个框、手套 31 个框、围巾 48 个框，且部分图片目标很小，属于典型的类别不均衡和小目标问题。后续可以通过对稀有类别过采样、复制粘贴增强、类别平衡采样或换用更强的检测主干（如 ResNet-50-FPN、Swin）来提升。')
    body(doc, '（3）衣着掩码在后处理下仍保持视觉可用。六张图的衣着占比在 0.439～0.874 之间；06 号黑色套装达到 0.874，因为上衣、长裤和靴子颜色统一、与背景对比清楚；04 号波点长裙 0.830，说明局部纹理判断保住了带印花的同色系衣物；03 号亮片礼服为 0.439，上半身覆盖正常，但下摆仍漏检，原因是 DeepLabV3 的 person 掩码本身只到裙身上半，后处理无法补回模型没有分割到的区域。')
    body(doc, '（4）推理速度满足交互演示。GPU 上 6 张图耗时 0.08～0.74 s，平均 0.34 s，最大分辨率 1152×2048 的秀场图最慢；同一张 01 号图在纯 CPU 上单图耗时约 1.62 s。训练侧 14 轮（含验证）共约 13 分钟，说明在普通笔记本 GPU 上就能完成一次完整微调，不需要昂贵算力。')

    heading(doc, '4.4  不足与改进方向', 2)
    body(doc, '（1）语义仍不完全对齐。检测支路虽然能输出 18 类框，但分割支路仍是 VOC 的 person/背景掩码加规则后处理，没有为每个 18 类目标输出像素级掩码；例如 05 号黑色手提包会被当作非皮肤区域留在橙色掩码内，03 号礼服下摆漏检也无法靠后处理补回。要真正实现 18 类服装解析，需要换用带像素级服饰标注的数据集（LIP、ATR、CIHP）或改用 Mask R-CNN 等实例分割模型。')
    body(doc, '（2）数据规模和类别均衡不足。当前 1158 张全部来自 Fashionpedia 验证集，训练集只有 926 张，部分类别只有二十来个框；测试集 116 张也偏小，AP 存在波动。后续可扩展到 Fashionpedia 训练集或其他公开时尚检测数据，增加稀有类别样本并做交叉验证。')
    body(doc, '（3）后处理仍受肤色假设限制。纹理感知过滤对米白、亮片、波点等衣物有效，但完全平滑且颜色接近肤色的区域仍可能误删，02 号工装胸口还有小块残留；未来可引入轻量皮肤分割或人体解析先验，减少手工阈值依赖。')
    body(doc, '（4）多人遮挡与边界精度。当前 6 张演示图均为单人，VOC 语义分割在多人相互遮挡时容易粘连；另外 DeepLabV3 输出步长为 8，边界存在 1～3 像素抖动。后续可以用实例分割处理多人，并加入边缘细化或 CRF 后处理。')

    # 五、总结
    heading(doc, '五、总结', 1)
    body(doc, '本文围绕课程第 3 章“基础时尚智能技术”，完成了一个自己训练 18 类检测器的时尚图像服装检测与解析系统。与最初的零训练演示相比，本次主要变化是：整理了 1158 张、18 类、4680 个框的 Fashionpedia 子集并完成 926/116/116 划分；基于 COCO 预训练初始化自己微调了 Faster R-CNN（MobileNetV3-Large + FPN），验证集 mAP@0.5 达到 0.330，独立测试集 mAP@0.5 为 0.294；分割侧保留 DeepLabV3 与头肩裁切、纹理感知肤色过滤，最终在 6 张演示图上输出“18 类检测框 + 半透明衣着掩码 + 轮廓”的融合结果，GPU 平均耗时 0.34 s。')
    body(doc, '这次实践也让我更清楚地看到检测与解析两条路线的差别：自己训练的检测器可以回答“这是上衣、连衣裙还是鞋”，但还不能回答“每个像素属于哪类服饰”；通用 VOC 分割模型能给出人体区域，却需要通过后处理才能接近衣着。下一步如果继续深入，应围绕像素级服装解析数据集、实例分割和类别不均衡三个方向展开，而不是只在后处理规则上做局部修补。')

    # 六、小组分工
    heading(doc, '六、小组分工', 1)
    body(doc, '本项目由 3 名同学组队完成，具体分工如表 5 所示。')
    body(doc, '史博磊负责检测数据处理、18 类检测模型训练与调参、检测/分割/后处理代码实现，以及模型接入和文档脚本修改；孙世全负责选题调研、论文撰写与参考文献整理；匡宇负责演示图测试、结果可视化、答辩 PPT 与 GitHub 仓库维护。三名成员在数据核对、结果检查和答辩准备阶段相互配合。')
    three_line_table(doc, ['成员', '主要工作', '产出'], [
        ['史博磊', '1158 张数据整理、18 类检测模型训练与调参、检测分割代码实现', 'train_detector.py、models/、detect_and_parse.py'],
        ['孙世全', '选题调研、论文撰写与排版、参考文献整理', '课程论文 Word'],
        ['匡宇', '演示测试、结果可视化、答辩 PPT 与仓库维护', 'results/、PPT、README'],
    ])
    caption(doc, '表 5  小组成员分工')

    # 参考文献
    heading(doc, '参考文献', 1)
    refs = [
        '[1] Ren S, He K, Girshick R, Sun J. Faster R-CNN: Towards real-time object detection with region proposal networks[J]. IEEE Transactions on Pattern Analysis and Machine Intelligence, 2017, 39(6): 1137-1149.',
        '[2] He K, Gkioxari G, Dollár P, Girshick R. Mask R-CNN[C]//Proceedings of the IEEE International Conference on Computer Vision (ICCV). Venice: IEEE, 2017: 2961-2969.',
        '[3] Chen L C, Papandreou G, Kokkinos I, Murphy K, Yuille A L. DeepLab: Semantic image segmentation with deep convolutional nets, atrous convolution, and fully connected CRFs[J]. IEEE Transactions on Pattern Analysis and Machine Intelligence, 2018, 40(4): 834-848.',
        '[4] Chen L C, Papandreou G, Schroff F, Adam H. Rethinking atrous convolution for semantic image segmentation[R]. arXiv preprint arXiv:1706.05587, 2017.',
        '[5] Lin T Y, Maire M, Belongie S, et al. Microsoft COCO: Common objects in context[C]//Proceedings of the European Conference on Computer Vision (ECCV). Zurich: Springer, 2014: 740-755.',
        '[6] Everingham M, Van Gool L, Williams C K I, Winn J, Zisserman A. The PASCAL Visual Object Classes (VOC) Challenge[J]. International Journal of Computer Vision, 2010, 88(2): 303-338.',
        '[7] Yamaguchi K, Kiapour M H, Ortiz L E, Berg T L. Parsing clothing in fashion photographs[C]//Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition (CVPR). Providence: IEEE, 2012: 3570-3577.',
        '[8] Liu Z, Luo P, Qiao S, Wang X, Tang X. DeepFashion: Powering robust clothes recognition and retrieval with rich annotations[C]//Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition (CVPR). Las Vegas: IEEE, 2016: 1096-1104.',
        '[9] Gong K, Liang X, Zhang D, Shen J, Lin L. Look into person: Self-supervised structure-sensitive learning and a new benchmark for human parsing[C]//Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition (CVPR). Honolulu: IEEE, 2017: 932-940.',
        '[10] 杨凯. 时尚智能：理论、技术及应用（课程讲义）[Z]. 计算机与人工智能学院, 2026.',
        '[11] TorchVision Contributors. torchvision.models — Object detection and semantic segmentation reference[EB/OL]. https://pytorch.org/vision/stable/models.html, 2026.',
        '[12] Jia M, Shi M, Chen S, et al. Fashionpedia: Ontology, Segmentation, and an Attribute Localization Dataset[C]//Proceedings of the European Conference on Computer Vision (ECCV). Glasgow: Springer, 2020: 316-332.',
    ]
    for r in refs:
        p = doc.add_paragraph()
        p.paragraph_format.line_spacing = 1.3
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.left_indent = Pt(24)
        p.paragraph_format.first_line_indent = Pt(-24)
        run = p.add_run(r)
        set_cn_font(run, '宋体', 10.5)

    out = os.path.join(BASE, '时尚智能-课程论文.docx')
    doc.save(out)
    text = '\n'.join(p.text for p in doc.paragraphs)
    cn = sum(1 for ch in text if '\u4e00' <= ch <= '\u9fff')
    print('已保存：', out)
    print('中文字符数约：', cn)


if __name__ == '__main__':
    build()