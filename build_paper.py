# -*- coding: utf-8 -*-
"""生成课程论文 Word 文档（含真实运行结果图与统计表）。"""

import os
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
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
    elif level == 2:
        set_cn_font(run, '黑体', 12, bold=True)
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


def three_line_table(doc, headers, rows, widths=None):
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

    # 每行禁止跨页断开；首行为标题行，跨页时自动重复
    for idx, row in enumerate(table.rows):
        trPr = row._tr.get_or_add_trPr()
        cant = OxmlElement('w:cantSplit')
        trPr.append(cant)
        if idx == 0:
            th = OxmlElement('w:tblHeader')
            trPr.append(th)

    # 三线表：上下粗线、表头下细线，去掉竖线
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

    # 页面设置
    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(2.54)
    sec.bottom_margin = Cm(2.54)
    sec.left_margin = Cm(3.0)
    sec.right_margin = Cm(3.0)

    # ---------------- 标题 ----------------
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(18)
    run = p.add_run('基于预训练模型的时尚图像服装检测与解析演示系统')
    set_cn_font(run, '黑体', 18, bold=True)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(16)
    run = p.add_run('史博磊    孙世全    匡宇')
    set_cn_font(run, '宋体', 12)

    # ---------------- 摘要 ----------------
    heading(doc, '摘  要', 1)
    body(doc, '服装检测与服装解析是时尚智能领域中最基础、也最具应用价值的两项视觉任务：前者回答“衣服在哪里”，后者回答“每个像素属于哪一类服饰”。本文以课程第 3 章给出的两组预训练模型为基础，构建了一个可直接运行和演示的时尚图像服装检测与解析系统。系统采用 Faster R-CNN（ResNet-50 + FPN 主干，COCO 预训练权重）完成服饰相关目标的边界框检测，采用 DeepLabV3（ResNet-50 + ASPP，VOC 预训练权重）完成像素级语义分割；考虑到通用分割模型只有“人—背景”这一粗粒度划分，本文进一步在人物掩码内部做头肩裁切与纹理感知的肤色过滤：先用逐行宽度轮廓定位颈肩分界、整块移除头部，再对剩余肤色候选做局部纹理判断，保留带纹理的同色系衣物并清理碎边，得到更接近“衣着区域”的解析掩码；最后把检测框、半透明掩码与掩码轮廓叠加到原图上，输出一张“检测 + 解析”的融合结果图。系统在 6 张不同风格的时尚图像（街头街拍、秀场礼服、棚拍、室内电商）上实测，人物检测置信度区间为 0.979～0.999，附加的手提包目标也能稳定检出，单图推理耗时（纯 CPU 环境）为 1.57～13.34 s，平均 5.4 s。实验表明，直接调用现成预训练模型即可获得可用的演示效果，但要达到商业级的细粒度服装解析，仍需引入专门的人体解析数据集与模型。本文最后分析了系统的优点与不足，并给出了改进方向。')

    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_before = Pt(9)
    run = p.add_run('关键词：')
    set_cn_font(run, '黑体', 12, bold=True)
    run2 = p.add_run('时尚智能；目标检测；服装解析；Faster R-CNN；DeepLabV3；语义分割；预训练模型')
    set_cn_font(run2, '宋体', 12)

    # ---------------- 一、引言 ----------------
    heading(doc, '一、引言', 1)
    heading(doc, '1.1  研究背景', 2)
    body(doc, '课程第 1 章指出，“时尚 + 智能”的协同发展已经从概念走向产业落地：在设计端，人工智能可以从海量在线时尚图片中'
              '感知流行趋势，为设计师提供灵感；在生产端，厂商通过收集和分析时尚数据实现精准的市场定位；在零售端，'
              '平台依据消费者的浏览与购买偏好提供个性化推荐；对消费者而言，最关心的是“如何穿得合适又时尚”，'
              '而这背后依赖的正是精美的服装搭配与高效的服装检索。上述所有环节的共同底座，是对图像中服装的“看得见、'
              '分得清”——也就是服装检测与服装解析。')
    body(doc, '课程第 3 章把时尚分析的基础任务归纳为服装检测、服装解析、服装属性预测与时尚检索等几类。其中服装检测着重于'
              '定位图像中所关注目标的位置，可分为基于边界框的检测和基于关键点的检测；服装解析则涉及定位和描述某个体'
              '所穿着的所有服装与配件，可以理解为给图片中人物的穿着做“像素级”的抠图和分类，精确地标出“这片像素是 T 恤”'
              '“那片像素是牛仔裤”。从技术谱系上看，服装解析本质上是面向通用物体的语义分割任务在服饰领域的一个特例。')

    heading(doc, '1.2  本 Demo 的定位与工作', 2)
    body(doc, '按照课程要求，本题目不追求训练新模型，而是“调用 PPT 中已给出的预训练模型，对若干张时尚图片进行检测和分割，'
              '并将结果可视化”，从而形成一个可演示的最小系统。围绕这一目标，本文完成了三项工作：')
    body(doc, '（1）整合两条预训练流水线。检测侧使用 torchvision 提供的 Faster R-CNN（ResNet-50 + FPN，COCO 预训练），'
              '分割侧使用 DeepLabV3（ResNet-50，VOC 预训练），两者共用同一套图像读取与张量预处理逻辑，避免重复编码。', indent=True)
    body(doc, '（2）设计轻量级的“服装解析”后处理。由于 VOC 预训练模型只输出 person、背景等 20 类，无法直接区分上衣、裤子、鞋履，本文在人物区域内先按头肩轮廓裁去头部，再用局部纹理区分平滑皮肤与带纹理的同色系衣物，配合连通域筛选与形态学清理，把“人体”收缩为“衣着”，使结果更接近服装解析的语义。', indent=True)
    body(doc, '（3）实现一键批量演示。给定一个图片目录，程序自动输出三类文件：融合结果图、四宫格对比图、二值掩码图，'
              '并打印每张图的检测结果、衣着像素占比与耗时，便于对比分析。', indent=True)
    body(doc, '需要说明的是，本文的目标是“理解流程、跑通演示、看清局限”，因此对模型精度不做过度包装：'
              '所有数据均来自本机真实推理，结果中出现的失败案例也一并保留并加以分析。')

    # ---------------- 二、相关技术 ----------------
    heading(doc, '二、相关技术介绍', 1)
    heading(doc, '2.1  目标检测：从 R-CNN 到 Faster R-CNN', 2)
    body(doc, '课程第 3 章指出，当前具有代表性的检测方法主要由一阶段目标检测算法和二阶段目标检测算法组成：一阶段以 YOLO 系列'
              '和无候选框系列（如 FCOS）为代表，二阶段以 R-CNN 系列为代表。两类方法的差别在于是否显式地产生候选区域：'
              '一阶段直接在特征图上回归类别与框，速度快；二阶段先产生候选区域再逐个精细分类与回归，精度更稳。'
              '本文选用的 Faster R-CNN 属于后者。')
    body(doc, 'Faster R-CNN 的核心贡献是用区域建议网络（Region Proposal Network，RPN）替代了此前依赖外部算法（如 Selective '
              'Search）的候选框生成过程，使检测真正端到端。其结构可拆成四部分：（1）主干网络，本文使用 ResNet-50，'
              '并接特征金字塔 FPN，把深层语义与浅层细节融合，从而同时适应大目标与小目标；（2）RPN，在特征图的每个位置上'
              '铺设多尺度、多长宽比的锚框（anchor），输出“该位置是否有目标”的得分与框的修正量；（3）RoI 池化/对齐，'
              '把不同大小的候选区域统一到固定尺寸的特征；（4）检测头，对每个候选区域做类别分类与边界框回归。'
              '训练时的损失是分类损失与回归损失之和，即多任务损失。')
    body(doc, 'COCO 数据集共 80 个类别，其中与“穿着与配饰”直接相关的有 person（人）、backpack（背包）、handbag（手提包）、'
              'tie（领带）、suitcase（行李箱）、umbrella（伞）等。本文据此构造了服饰相关类别索引集合，'
              '把检测结果限定在这些类别上，过滤掉 car、chair 等无关目标，使演示界面更干净。')

    heading(doc, '2.2  服装解析：作为特例的语义分割', 2)
    body(doc, '语义分割要求为每个像素预测一个类别标签，是比检测更细的“像素级分类”。课程第 3 章介绍了服装解析的两条技术路线：'
              '传统方法以条件随机场（CRF）为代表，先用人体姿态估计得到头、肩、膝等关键点，再把少量超像素作为基本单元，'
              '用一元势函数描述单个超像素的类别倾向、用成对势函数保持空间一致性，并引入人体肢体变量约束“帽子在头上、'
              '不在脚上”这类常识；深度学习路线则以全卷积网络为基础，逐步演进到 DeepLab 系列。')
    body(doc, 'DeepLab 系列的关键设计有三点：（1）把分类网络的全连接层换成卷积层，得到全卷积结构，从而支持任意尺寸输入并输出'
              '同尺寸的概率图；（2）使用空洞卷积（atrous convolution）在不增加参数量的前提下扩大感受野，'
              '避免反复下采样造成的分辨率损失；（3）提出空间金字塔池化 ASPP，用不同空洞率的并行卷积分支捕捉多尺度上下文。'
              'DeepLabV3 进一步改进了 ASPP（加入全局平均池化分支与批归一化），并在训练时使用逐步提升的输出步长策略。'
              '本文使用的 deeplabv3_resnet50 即在 PASCAL VOC 20 类上预训练的版本，输出为 21 通道（含背景）的类别得分图，'
              '取通道维度的 argmax 即得逐像素类别索引，其中索引 15 对应 person。')

    heading(doc, '2.3  可视化方法', 2)
    body(doc, '可视化的目标不是“好看”，而是“可判读”。本文采用三层叠加策略：第一层用 OpenCV 的 rectangle 绘制检测框，'
              '并按类别固定颜色，框上方写“类别: 置信度”；第二层把服装掩码以固定橙色、按 0.35 的权重与原图加权融合'
              '（addWeighted），既能看清衣着位置，又不遮住衣服本身的纹理与颜色；第三层用 findContours + drawContours'
              '勾出掩码外轮廓，强调边界。左上角另加一个白色图例块，统计各类别数量，方便答辩时快速说明。')

    # ---------------- 三、系统实现 ----------------
    heading(doc, '三、系统实现', 1)
    heading(doc, '3.1  总体流程', 2)
    body(doc, '系统总体流程如图 1 所示。输入图像先统一做 RGB 转换与 ToTensor，随后分两路并行：左路送入 Faster R-CNN 得到检测框、类别与置信度；右路送入 DeepLabV3 得到逐像素类别图，再把 person 区域经头肩裁切与纹理感知的肤色过滤收缩为衣着掩码；两路结果最后在可视化模块中叠加，输出融合图。')
    add_image(doc, os.path.join(DOCS, 'fig_flow.png'), 13.5)
    caption(doc, '图 1  系统总体处理流程')

    heading(doc, '3.2  运行环境与依赖', 2)
    body(doc, '实验环境如表 1 所示。需要说明的是，本次实验使用纯 CPU 推理（PyTorch 的 CPU 版本），'
              '目的是保证在任意一台没有独立显卡的电脑上也能复现；若有 NVIDIA 显卡，只需把 device 设为 cuda 即可，'
              '单图耗时通常可降到 0.3 s 量级。')
    three_line_table(doc,
                     ['项目', '配置'],
                     [['操作系统', 'Windows 11（UEFI + GPT）'],
                      ['处理器', 'AMD Ryzen 9 7940HX，16 核 32 线程'],
                      ['内存', '16 GB'],
                      ['Python', '3.13'],
                      ['深度学习框架', 'PyTorch 2.15.0+cpu / torchvision 0.29.2+cpu'],
                      ['图像处理', 'OpenCV（headless）4.x、NumPy、Pillow'],
                      ['预训练权重', 'fasterrcnn_resnet50_fpn、deeplabv3_resnet50（COCO 预训练）']],
                     )
    caption(doc, '表 1  实验环境与依赖配置')

    heading(doc, '3.3  检测模块实现', 2)
    body(doc, '检测模块先加载模型并切到 eval 模式，再对图像做 ToTensor 转换，随后在 torch.no_grad() 下前向，'
              '取出 boxes、scores、labels 三个张量，按置信度阈值（默认 0.5）与服饰类别集合做双重过滤。'
              '关键代码如图 2 所示，完整实现见仓库中的 detect_and_parse.py。')
    add_image(doc, os.path.join(DOCS, 'fig_code.png'), 15.0)
    caption(doc, '图 2  系统关键实现代码（节选）')

    heading(doc, '3.4  解析模块与服装区域后处理', 2)
    body(doc, '分割模块在 ToTensor 之后还需按 ImageNet 的均值方差做标准化（mean=[0.485,0.456,0.406]，'
              'std=[0.229,0.224,0.225]），否则预训练权重的统计假设被破坏，输出会明显退化。前向后取 out[0] 在通道维 argmax，'
              '得到与原图同尺寸的类别索引图。')
    body(doc, '由于 VOC 模型的 person 类别覆盖了整个身体（含皮肤、头发、手足），直接拿它当“服装掩码”会把脸部、手臂、小腿也涂上颜色。为此本文设计了两步后处理。第一步是头肩裁切：统计人物掩码每一行的宽度，在人物高度 10%～32% 的范围内找最窄处作为颈部，再向下找到宽度明显变宽的肩部位置，把分界线以上整块去掉，这样不依赖发色阈值也能去掉浅色头发、眼镜和五官。第二步是纹理感知的肤色过滤：在身体区域内按 HSV 阈值（色相 0～25 或 160～179、饱和度 40～180、明度不低于 90）得到肤色候选，再计算灰度图的局部标准差（窗口边长取图像宽度的 0.9%，阈值 8.0）；皮肤通常比较平滑，而米白西装、亮片礼服、波点长裙等带纹理或印花的同色系衣物局部起伏更大，因此保留带纹理的候选、去掉平滑皮肤，并清掉平滑皮肤边缘一圈的细碎残留；随后只保留面积不小于人物像素 5% 的候选连通块，最后用 5×5 椭圆开运算和 7×7 闭运算整理边界，得到衣着区域。该策略明显改善了米白、亮片和波点类衣物的漏检，但对完全平滑且颜色接近肤色的区域仍可能误删；如果人物掩码本身没有覆盖到裙摆，后处理也无法补回。这些将在后文分析。')

    heading(doc, '3.5  融合可视化与批量输出', 2)
    body(doc, '融合模块先画检测框，再把掩码以橙色叠加，最后描边并加图例。程序支持两种输入方式：传入单张图片，'
              '或传入目录批量处理。每张图输出三个文件——{name}_fused.jpg（融合结果）、{name}_panel.jpg（原图/检测/分割/融合'
              '四宫格）、{name}_mask.png（二值衣着掩码）。另有 make_gallery.py 可把多张融合结果拼成一张总览图，'
              '便于放进论文和答辩 PPT。')

    # ---------------- 四、结果与分析 ----------------
    heading(doc, '四、演示结果与分析', 1)
    heading(doc, '4.1  测试数据与设置', 2)
    body(doc, '测试集共 6 张图片，覆盖四种典型场景：街头斑马线通勤穿搭、街头连体工装、秀场香槟金亮片鱼尾礼服、'
              '室内粉色波点长裙（含手提包）、街头球衣短裤（含大手提包）、棚拍黑色西装套装（含手提包）。'
              '其中 04、05、06 三张含手提包；前 3 张为单人、无配饰的干净场景，后 3 张用于检验检测模块对非人物类服饰目标的响应。'
              '所有图片均保持原始分辨率输入，不做缩放。为了把数据规模扩充到几百张，项目在 data/fp300/ 目录整理了 300 张扩展数据集图片'
              '（46 类服饰/配饰标签、2449 个检测框），全部按统一规范转换为 COCO 标注格式，'
              '作为后续训练与批量测试的数据池。6 张自采演示图的实测统计如表 2。')
    three_line_table(doc,
                     ['测试图', '分辨率', '检测结果（置信度）', '衣着占比', '耗时/s'],
                     [['01_street_suit', '480×720', 'person(0.999)', '0.682', '3.06'],
                      ['02_street_jumpsuit', '667×1000', 'person(0.998)', '0.611', '4.28'],
                      ['03_runway_gown', '1152×2048', 'person(0.992)', '0.439', '13.34'],
                      ['04_indoor_dress', '320×320', 'person(0.979)、handbag(0.979)', '0.830', '1.57'],
                      ['05_street_jersey', '1072×1544', 'person(0.999)、handbag(0.959,0.560)', '0.522', '7.96'],
                      ['06_studio_suit', '320×425', 'person(0.999)、handbag(0.976)', '0.874', '1.96']],
                     )
    caption(doc, '表 2  六张测试图的实测结果统计（纯 CPU）')

    heading(doc, '4.2  结果展示', 2)
    body(doc, '图 3 给出 01 号图的四宫格对比：左上是原图，右上是检测结果（绿色框 person: 1.00），左下是 DeepLabV3 的逐像素类别图（紫色区域为 person），右下是融合结果。可以看到，白色西装外套、黑色连衣裙与黑色单鞋被橙色掩码完整覆盖，而脸部、头发和腿部基本未被涂色，说明头肩裁切与纹理感知的肤色过滤达到了设计目的。')
    add_image(doc, os.path.join(RESULTS, '01_street_suit_panel.jpg'), 13.0)
    caption(doc, '图 3  单图四宫格对比（01_street_suit）')

    body(doc, '图 4 把 6 张图的融合结果拼在一起，可以直观比较不同风格与不同背景下的稳定性。')
    add_image(doc, os.path.join(RESULTS, 'gallery_fused.jpg'), 15.5)
    caption(doc, '图 4  六张测试图的融合结果总览')

    heading(doc, '4.3  效果分析', 2)
    body(doc, '（1）检测稳定。6 张图的人物目标全部以 0.979 以上的置信度被检出，没有漏检；04、05、06 三张含包的图也都检出了手提包，'
              '说明 COCO 预训练特征对“人 + 配饰”这一常见组合具有较强的迁移能力。')
    body(doc, '（2）解析结果在视觉上可用。六张图的衣着占比在 0.439～0.874 之间（表 2）。06 号黑色套装的衣着占比达到 0.874，是一组中最高的，因为上衣、长裤和靴子颜色统一、与背景对比清楚；04 号波点长裙达到 0.830，说明局部纹理判断保住了带印花的同色系衣物；01 号米白西装的衣着占比为 0.682，白西装、黑裙和黑鞋都被完整覆盖；02 号和 05 号分别为 0.611 和 0.522，整体与衣着轮廓贴合。03 号亮片礼服为 0.439，上半身覆盖正常，但下摆仍漏检，原因是 DeepLabV3 的 person 掩码本身只到裙身上半（约 y=1108，原图高 2048），后处理无法补回模型没有分割到的区域。')
    body(doc, '（3）流程可复现。从装依赖到出结果，只需 pip install -r requirements.txt 与一条命令；'
              '预训练权重首次运行自动下载（约 160 MB + 230 MB），之后走本地缓存。')

    heading(doc, '4.4  不足与改进方向', 2)
    body(doc, '（1）语义粒度不足。受限于 VOC 的 20 类标签体系，系统只能区分“人 / 背景”，无法输出上衣、裤子、裙、鞋等细分类别，'
              '这与课程第 3 章所描述的真正意义上的服装解析仍有差距。这是本文最主要的局限。')
    body(doc, '（2）后处理仍受限于肤色假设和分割掩码质量。改进后的纹理感知过滤已能保住米白西装、亮片礼服和波点长裙，但 02 号工装胸口仍有一小块肤色被保留，05 号的黑色手提包也被当作非皮肤区域留在掩码中；03 号礼服的下摆漏检，则是因为 DeepLabV3 的 person 掩码本身只到裙身上半，后处理无法补回。可见仅靠颜色与纹理规则只能缓解误判，无法从根本上区分皮肤、衣物和配饰。')
    body(doc, '（3）边界不够精细。DeepLabV3 的输出步长为 8，边缘存在 1～3 像素的抖动；半透明叠加后边界仍略显粗糙，'
              '难以直接用于虚拟试衣这类需要精确掩码的下游任务。')
    body(doc, '（4）多人场景与遮挡未专门处理。本文刻意避开多人图，是因为 VOC 模型对相互遮挡的人物容易产生粘连掩码。')
    body(doc, '针对上述问题，可从四个方向改进：一是换用专门的服装解析数据集（如 LIP、ATR、CIHP）训练的模型（如 SCHP、Graphonomy），直接输出 20 类以上的服饰标签；二是把检测换成实例分割（Mask R-CNN），让每个目标自带独立掩码，天然处理多人场景；三是在后处理中引入更细的皮肤分割或人体解析先验（如颜色聚类、GrabCut 或轻量人体解析模型），减少对平滑同色系区域和配饰的误判；四是引入服装属性预测分支，把“检测—解析—属性”串成完整的时尚分析链路，呼应用户“穿得合适又时尚”的真实需求。')

    # ---------------- 五、总结 ----------------
    heading(doc, '五、总结', 1)
    body(doc, '本文围绕课程第 3 章“基础时尚智能技术”，完成了一个基于预训练模型的时尚图像服装检测与解析演示系统。系统以 Faster R-CNN 解决“衣服在哪里”，以 DeepLabV3 解决“哪些像素属于人”，并通过头肩裁切与纹理感知的肤色过滤把人体区域收缩为衣着区域，最后以“框 + 半透明掩码 + 轮廓”的三层叠加完成可视化。6 张不同风格图像的真实运行结果表明，现成预训练模型足以支撑一个可演示、可答辩的原型，人物检测置信度均在 0.98 以上，平均单图耗时 5.4 s（纯 CPU）。')
    body(doc, '更重要的是，这次实践让我具体地看到了“通用视觉模型”与“时尚领域需求”之间的落差：通用模型知道“这是一个人”，'
              '却不知道“这是西装外套配黑色连衣裙”。要把演示系统变成真正可用的工具，必须引入领域数据集与更细的标签体系，'
              '这也是后续学习和研究的方向。')

    # ---------------- 成员分工 ----------------
    heading(doc, '六、小组分工', 1)
    body(doc, '本项目由 3 名同学组队完成，具体分工如表 3 所示。')
    body(doc, '史博磊负责检测与分割代码实现及后处理算法调参，主要完成 detect_and_parse.py 等核心程序；'
              '孙世全负责选题调研、论文撰写与参考文献整理，完成课程论文的撰写与排版；'
              '匡宇负责测试图收集、结果可视化以及答辩 PPT 与仓库维护，完成结果图、演示界面截图与汇报材料的整理。'
              '三名成员在数据整理、结果核对和答辩准备阶段相互配合。')
    three_line_table(doc,
                     ['成员', '主要工作', '产出'],
                     [['史博磊', '检测与分割代码实现、头肩裁切与纹理感知肤色过滤调参', 'detect_and_parse.py'],
                      ['孙世全', '选题调研、论文撰写、参考文献整理', '课程论文 Word'],
                      ['匡宇', '测试图收集、结果可视化、答辩 PPT 与仓库维护', 'results/、PPT、README']],
                     )
    caption(doc, '表 3  小组成员分工')

    # ---------------- 参考文献 ----------------
    heading(doc, '参考文献', 1)
    refs = [
        '[1] Ren S, He K, Girshick R, Sun J. Faster R-CNN: Towards real-time object detection with region proposal networks[J]. '
        'IEEE Transactions on Pattern Analysis and Machine Intelligence, 2017, 39(6): 1137-1149.',
        '[2] He K, Gkioxari G, Dollár P, Girshick R. Mask R-CNN[C]//Proceedings of the IEEE International Conference on '
        'Computer Vision (ICCV). Venice: IEEE, 2017: 2961-2969.',
        '[3] Chen L C, Papandreou G, Kokkinos I, Murphy K, Yuille A L. DeepLab: Semantic image segmentation with deep '
        'convolutional nets, atrous convolution, and fully connected CRFs[J]. IEEE Transactions on Pattern Analysis and '
        'Machine Intelligence, 2018, 40(4): 834-848.',
        '[4] Chen L C, Papandreou G, Schroff F, Adam H. Rethinking atrous convolution for semantic image segmentation[R]. '
        'arXiv preprint arXiv:1706.05587, 2017.',
        '[5] Lin T Y, Maire M, Belongie S, et al. Microsoft COCO: Common objects in context[C]//Proceedings of the European '
        'Conference on Computer Vision (ECCV). Zurich: Springer, 2014: 740-755.',
        '[6] Everingham M, Van Gool L, Williams C K I, Winn J, Zisserman A. The PASCAL Visual Object Classes (VOC) '
        'Challenge[J]. International Journal of Computer Vision, 2010, 88(2): 303-338.',
        '[7] Yamaguchi K, Kiapour M H, Ortiz L E, Berg T L. Parsing clothing in fashion photographs[C]//Proceedings of the '
        'IEEE Conference on Computer Vision and Pattern Recognition (CVPR). Providence: IEEE, 2012: 3570-3577.',
        '[8] Liu Z, Luo P, Qiao S, Wang X, Tang X. DeepFashion: Powering robust clothes recognition and retrieval with rich '
        'annotations[C]//Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition (CVPR). '
        'Las Vegas: IEEE, 2016: 1096-1104.',
        '[9] Gong K, Liang X, Zhang D, Shen J, Lin L. Look into person: Self-supervised structure-sensitive learning and a '
        'new benchmark for human parsing[C]//Proceedings of the IEEE Conference on Computer Vision and Pattern '
        'Recognition (CVPR). Honolulu: IEEE, 2017: 932-940.',
        '[10] 杨凯. 时尚智能：理论、技术及应用（课程讲义）[Z]. 计算机与人工智能学院, 2026.',
        '[11] TorchVision Contributors. torchvision.models — Object detection and semantic segmentation reference[EB/OL]. '
        'https://pytorch.org/vision/stable/models.html, 2026.',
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
    print('已保存：', out)

    # 统计字数（中文字符 + 英文单词粗估）
    import re
    text = '\n'.join(p.text for p in doc.paragraphs)
    cn = len(re.findall(r'[\u4e00-\u9fa5]', text))
    print(f'中文字符数约：{cn}')


if __name__ == '__main__':
    build()
