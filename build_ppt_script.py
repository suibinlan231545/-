# -*- coding: utf-8 -*-
"""生成《时尚智能-答辩PPT讲解稿.docx》：按 12 页 PPT 顺序整理逐页口语化讲稿与备答问题。"""
import os

from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, '时尚智能-答辩PPT讲解稿.docx')


def set_run_font(run, name='宋体', size=12, bold=False, color=None):
    run.font.name = name
    run.font.size = Pt(size)
    run.bold = bold
    run._element.rPr.rFonts.set(qn('w:eastAsia'), name)
    if color is not None:
        run.font.color.rgb = RGBColor(*color)


def set_cell_borders(cell, sz=4):
    tcPr = cell._tc.get_or_add_tcPr()
    borders = tcPr.find(qn('w:tcBorders'))
    if borders is None:
        borders = OxmlElement('w:tcBorders')
        tcPr.append(borders)
    for edge in ('top', 'left', 'bottom', 'right'):
        el = OxmlElement(f'w:{edge}')
        el.set(qn('w:val'), 'single')
        el.set(qn('w:sz'), str(sz))
        el.set(qn('w:space'), '0')
        el.set(qn('w:color'), '000000')
        borders.append(el)


def body(doc, text, size=12, indent=True, align=WD_ALIGN_PARAGRAPH.JUSTIFY,
         before=0, after=0, line=1.5):
    p = doc.add_paragraph()
    p.alignment = align
    pf = p.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
    pf.line_spacing = line
    if indent:
        pf.first_line_indent = Pt(size * 2)
    r = p.add_run(text)
    set_run_font(r, '宋体', size)
    return p


def heading(doc, text, size=14, before=12, after=4):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
    pf.line_spacing = 1.3
    pf.keep_with_next = True
    r = p.add_run(text)
    set_run_font(r, '黑体', size, bold=False)
    return p


def make_table(doc, rows, widths):
    table = doc.add_table(rows=len(rows), cols=3)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            cell = table.cell(i, j)
            cell.width = Cm(widths[j])
            set_cell_borders(cell)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            r = p.add_run(val)
            set_run_font(r, '黑体' if i == 0 else '宋体', 10.5, bold=False)
    return table


SLIDES = [
    ("第 1 页｜封面", "约 30 秒",
     "各位老师好，我们组做的是课程第 3 章的“基础时尚智能技术”。我们的题目是《基于自训练 18 类检测器的时尚图像服装检测与解析系统》。这一版和之前不一样：检测模型是我们自己在 1158 张时尚图上训练出来的，可以检测 18 个服饰和配饰类别；分割支路继续用 DeepLabV3，再加头肩裁切和纹理感知肤色过滤；另外配了一个桌面界面。我们组的三位成员是史博磊、孙世全和匡宇。"),
    ("第 2 页｜选题背景与课程对应", "约 45 秒",
     "先说为什么选这个题目。讲义 1.4 节提到“时尚＋智能”的协同发展，设计、生产、零售和消费者几个环节，都需要先把服装“看得见、分得清”这件事做好。课程第 3 章正好讲了服装检测和服装解析：检测输出边界框、类别和置信度，解析输出像素级区域。\n我们这一版做了三件事：第一，整理 1158 张时尚图，归并成 18 类、4680 个检测框；第二，自己训练 18 类 Faster R-CNN，验证集 mAP@0.5 是 0.330；第三，保留 DeepLabV3 后处理，再加上桌面界面和 6 张图测试。课程要求的论文、PPT、公开仓库和可运行代码，四项都已经完成。"),
    ("第 3 页｜相关技术：自训练检测器 + 预训练分割", "约 55 秒",
     "这一页记两个模型的分工。\n检测侧是自己训练的 Faster R-CNN，主干是 MobileNetV3-Large 加 FPN，显存 8 GB 就能跑。它先加载 COCO 预训练权重，把分类头换成 18 类加背景，然后做两阶段微调：冻结主干训练 10 轮，再解冻主干训练 4 轮，最后输出 18 类检测框、类别和置信度。\n分割侧仍然是 VOC 预训练的 DeepLabV3，核心是空洞卷积和 ASPP，输出 21 个通道，但和人体有关的只有 person 一类。所以我们用头肩裁切和纹理感知肤色过滤，把整具人体收缩成衣着掩码。一句话，检测器回答“这是什么服饰”，分割后处理回答“哪些像素是衣着”。"),
    ("第 4 页｜系统总体流程", "约 35 秒",
     "流程可以概括成一句话：一张图片进来，两条支路并行，最后在可视化层汇合。\n第一步是统一预处理，检测支路做 RGB 转换和 ToTensor，分割支路另外做 ImageNet 均值方差标准化。\n第二步，检测支路用自己训练的 18 类 Faster R-CNN 输出检测框、类别和置信度。\n第三步，解析支路用 DeepLabV3 得到 person 区域，再按头肩宽度轮廓去掉头部，用纹理感知肤色过滤收缩成衣着掩码。\n最后把 18 类框、半透明掩码和轮廓线叠在一起，输出一张结果图。"),
    ("第 5 页｜数据准备与类别归并", "约 50 秒",
     "这一页是数据准备。图片池一共 1164 张，其中 1158 张来自 Fashionpedia 验证集，采用 CC BY 4.0 公开许可，6 张演示图只做最终测试，两边没有重复。\nFashionpedia 原始有 46 类，既包括衣服主体，也包括领口、袖口这些细节，直接做 46 类会有很多碎框，所以我们归并成 18 个主要类别：上衣、夹克、大衣、连衣裙、连体裤、裤子、短裤、裙子、鞋、袜子打底裤、包、腰带、帽子、眼镜、头饰、手套、手表和围巾。保留 4680 个检测框后，固定随机种子 42，按 926、116、116 划分训练、验证和测试集。\n标注继承公开数据，我们没有手工重标，6 张演示图逐张做了人工核对。"),
    ("第 6 页｜自训练检测器：两阶段微调", "约 50 秒",
     "这一页讲检测器自己怎么训练。输入短边 640、长边不超过 960，批大小 4，开混合精度。第一阶段冻结主干训练 10 轮，学习率 0.002，只训练 RPN 和检测头；第二阶段解冻主干、冻结 BN 统计量，再微调 4 轮，主干学习率 3e-5、检测头 2e-4。一共 14 轮，大约 13 分钟，训练损失从 1.075 降到 0.605。\n最终验证集 mAP@0.5 是 0.330，116 张独立测试集 mAP@0.5 是 0.294。表现比较好的是连衣裙 0.780、裤子 0.704、鞋 0.627、上衣 0.531、包 0.415。连体裤、手套、手表在训练集里分别只有 21、31、84 个框，测试 AP 为 0，这是后面要改进的地方。"),
    ("第 7 页｜关键实现（代码）", "约 40 秒",
     "这一页看关键代码。第一个是 18 类检测：加载我们自己训练的模型权重，置信度阈值取 0.5，直接输出 18 类英文标签，不再过滤 COCO 的 person 和 handbag。\n第二个是分割输入和后处理：分割前按 ImageNet 的均值和方差做标准化，否则和预训练时的特征统计对不上；后处理分两步，先按头肩轮廓去掉头部，再在身体区域内对肤色候选做局部纹理判断，保留带纹理的同色系衣物，去掉平滑皮肤，最后做连通域筛选和形态学清理。完整代码在仓库 detect_and_parse.py。"),
    ("第 8 页｜实验设置与实测结果", "约 45 秒",
     "这一页是 6 张演示图的实测结果，都是用自己训练的模型在 RTX 4070 Laptop GPU 上跑的。01 号街头西装检出 6 个框，包括鞋 0.945、上衣 0.712、连衣裙 0.534，衣着占比 0.682，耗时 0.50 秒；02 号街头工装检出鞋、连衣裙和裤子；03 号秀场礼服检出两个连衣裙框，占比 0.439，耗时 0.74 秒；04 号室内长裙检出包 0.947 和连衣裙 0.682；05 号街头球衣检出鞋 0.994、包 0.987，还有上衣和裤子；06 号棚拍套装检出鞋、包、裤子和上衣，衣着占比最高 0.874。六张图 GPU 平均 0.34 秒，纯 CPU 跑 01 号图大约 1.62 秒。"),
    ("第 9 页｜结果展示（一）：单图四种视图", "约 35 秒",
     "先看 01 号街头西装图的四宫格。左上是原图；右上是 18 类检测结果，检出 6 个框，3 个鞋、2 个上衣和 1 个连衣裙，最高置信度是 shoe 0.945；左下是分割结果，紫色区域是 person，覆盖整具身体；右下是融合结果，白西装、黑裙和黑鞋被橙色掩码覆盖，脸部、头发和腿基本没有被涂色。说明在换成自己训练的 18 类检测器之后，原来的头肩裁切加纹理感知肤色过滤仍然能保住衣着区域。"),
    ("第 10 页｜结果展示（二）：六图对比与效果分析", "约 40 秒",
     "这一页把 01 到 06 六张图横着排在一起。检测方面，6 张图一共检出 30 个 18 类框；04、05、06 三张含包的图都检出了 bag，其中 05 号有两个；鞋在 01、02、05、06 都稳定检出。解析方面，六张图的衣着占比在 0.439 到 0.874 之间，06 号黑色套装最高，03 号亮片礼服最低；03 号上半身覆盖正常，但下摆漏检，是 DeepLabV3 的 person 掩码本身只到裙身上半，后处理补不回来。05 号的手提包也会被当作非皮肤区域留在掩码里。速度方面，GPU 平均 0.34 秒，比旧版的 CPU 推理快很多。"),
    ("第 11 页｜开源仓库与可视化界面", "约 40 秒",
     "这一页是 GitHub 公开仓库和桌面界面。仓库地址是 github.com/suibinlan231545/-，main 分支，老师可以不用申请权限直接打开；里面已经放好自训练脚本 train_detector.py、finetune_detector.py，主程序 detect_and_parse.py，界面 gui_app.py，1158 张数据说明、训练权重和全部结果图。\n右边是界面截图，用 Python 自带的 tkinter 写，三步就能用：装依赖、运行 python gui_app.py、选图后点开始检测。结果可以在融合结果、四宫格对比和衣着掩码三种视图之间切换，状态栏显示类别、衣着占比和耗时，结果自动保存到 results 文件夹。"),
    ("第 12 页｜不足、改进方向与总结", "约 60 秒",
     "最后说不足和改进。第一，语义还是不完全对齐：检测侧有 18 类框，但分割侧只取 person，要真正做到 18 类像素级解析，需要换 LIP、ATR 这类解析数据或改用 Mask R-CNN。第二，稀有类别弱，连体裤、手套、手表 AP 为 0，需要过采样和数据增强。第三，后处理仍有残留，02 号胸口、05 号包、03 号下摆都是例子，可以引入人体解析先验。第四，边界有一到三像素抖动，多人遮挡会粘连，需要边缘细化或实例掩码。\n总结一下，我们在 1158 张、18 类数据上自己训练了检测器，验证 mAP 0.330、测试 mAP 0.294，再配合 DeepLabV3 后处理得到衣着掩码；6 张演示图 GPU 平均 0.34 秒。分工上，史博磊负责数据、训练和代码，孙世全负责调研和论文，匡宇负责测试、可视化、PPT 和仓库。我的汇报就到这里，谢谢各位老师，请批评指正。"),
]

QA = [
    ('数据集是哪来的？真的是 1000 多张吗？',
     '检测数据集主要是 1158 张，来自公开的 Fashionpedia 验证集划分，采用 CC BY 4.0 许可；把原始 46 类归并成 18 个主要服饰和配饰类别，保留 4680 个检测框，按 926/116/116 划分训练、验证和测试集。'
     '另外 6 张是公开渠道的演示测试图，只做最终可视化测试、不参与训练，与 1158 张训练池没有重复。所以整个图片池是 1164 张。1158 张的标注继承公开数据，没有手工重标；6 张演示图逐张核对过。'),
    ('COCO 预训练是什么意思？你们到底自己训练了什么？',
     'COCO 预训练只是给检测模型提供一个初始化起点，让主干一开始就懂边缘、纹理和常见物体形状。我们加载的是 torchvision 的 fasterrcnn_mobilenet_v3_large_fpn 的 COCO 权重，然后把它原来的分类头替换成 18 类加背景，共 19 类，再在 1158 张 Fashionpedia 自己划分的训练集上做两阶段微调：冻结主干 10 轮，再解冻主干、冻结 BN 微调 4 轮。'
     '最后用的是我们自己训练保存的 models/fashion_detector_18class.pth，不是直接拿 COCO 权重推理。分割模型则仍是 VOC 预训练的 DeepLabV3，只负责 person 区域，后面再做规则后处理。'),
    ('为什么测试集 mAP 只有 0.294？',
     '主要有三个原因：一是训练集只有 926 张，对 18 类检测来说偏小；二是类别很不均衡，鞋有 1566 个框，连体裤只有 21 个、手套 31 个、围巾 48 个，稀有类别测试 AP 是 0；三是我们只微调了 14 轮，主干还是轻量的 MobileNetV3-Large。'
     '从类别看，连衣裙 0.780、裤子 0.704、鞋 0.627、上衣 0.531、包 0.415，主要服饰大类已经可用；提升方向是扩充数据、对稀有类过采样、换更强主干或更多训练轮数。'),
    ('为什么不用原来的 300 张扩展集？',
     '原来的 data/fp300 是早期按 46 类整理的版本，和现在 18 类的口径不一致。这次重新整理了 1158 张、18 类、4680 个框的 fp1158 数据集，训练和评测统一使用这一套，避免口径混淆；fp300 只作为旧版资料保留，不混进新训练集。'),
    ('分割模型也是自己训练的吗？',
     '不是。分割侧仍然是 PASCAL VOC 预训练的 DeepLabV3，它只输出 VOC 的 20 类加背景，与人体有关的只有 person 一类，分不出上衣、裤子、裙子。'
     '所以我们没有把 VOC 分割当作最终服装解析结果，而是把它得到的 person 掩码做头肩裁切和纹理感知肤色过滤，收缩成衣着掩码；真正自己训练的是 18 类检测器。后续如果换成 LIP、ATR 这类带服装类别的像素标注数据，或者用 Mask R-CNN，才能实现 18 类像素级解析。'),
    ('训练用了多久？普通电脑能复现吗？',
     '训练在 RTX 4070 Laptop 8 GB 上完成，两阶段共 14 轮，约 13 分钟；推理在 GPU 上 6 张演示图平均 0.34 秒一张，纯 CPU 跑 01 号图大约 1.62 秒。'
     '仓库里给了 train_detector.py、finetune_detector.py、detect_and_parse.py、gui_app.py 和 requirements.txt，按 README 的快速开始即可复现；权重文件约 72.9 MB，已经放在 models/ 目录。'),
]


def main():
    doc = Document()
    sec = doc.sections[0]
    sec.top_margin = Cm(2.5)
    sec.bottom_margin = Cm(2.5)
    sec.left_margin = Cm(2.8)
    sec.right_margin = Cm(2.8)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run('《时尚智能：理论、技术及应用》课程项目答辩讲解稿')
    set_run_font(r, '黑体', 16)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run('基于自训练 18 类检测器的时尚图像服装检测与解析系统')
    set_run_font(r, '黑体', 13)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(10)
    r = p.add_run('小组成员：史博磊　孙世全　匡宇　　配合 PPT 页码：共 12 页')
    set_run_font(r, '宋体', 11)

    body(doc, '这份讲稿按答辩 PPT 的 12 页顺序编写，每页对应一张幻灯片，正常语速大约 9 分钟。'
              '每页开头标了建议时长，照着念即可；页面切换处不用停顿太久。',
         size=11, indent=True, after=4)

    heading(doc, '一、时间分配', 14, before=6, after=4)
    rows = [['页码', '内容', '建议时长']]
    for title, dur, _ in SLIDES:
        left, right = title.split('｜', 1)
        rows.append([left.replace('第 ', '').replace(' 页', ''), right, dur])
    rows.append(['合计', '—', '约 9 分钟'])
    make_table(doc, rows, [1.4, 9.2, 3.2])

    heading(doc, '二、逐页讲稿', 14, before=14, after=4)
    for title, dur, text in SLIDES:
        heading(doc, f'{title}（{dur}）', 12.5, before=10, after=2)
        for para in text.split('\n'):
            body(doc, para, size=12, indent=True, after=0)

    heading(doc, '三、可能被问到的问题（备答）', 14, before=16, after=4)
    for i, (q, a) in enumerate(QA, 1):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        pf = p.paragraph_format
        pf.space_before = Pt(3)
        pf.space_after = Pt(0)
        pf.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
        pf.line_spacing = 1.5
        r = p.add_run(f'问题 {i}：{q}')
        set_run_font(r, '黑体', 12)
        body(doc, '答：' + a, size=12, indent=True, after=2)

    doc.save(OUT)
    print('已保存：', OUT)


if __name__ == '__main__':
    main()